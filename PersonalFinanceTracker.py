# Personal Finance Tracker Project

import sys
import numpy as np
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QGridLayout, QLabel, QPushButton, QLineEdit, QComboBox, QDateEdit, 
                             QTextEdit, QTableWidget, QTableWidgetItem, QDialog, QDialogButtonBox, 
                             QMessageBox, QRadioButton, QButtonGroup, QGroupBox, 
                             QProgressBar, QTabWidget)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor, QDoubleValidator

import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

class Main_window(QWidget):
    def __init__(self):
        super().__init__()
        self.transactions = []
        self.amounts = np.array([])
        self.types = np.array([])
        self.categories = np.array([])

        self.hdline = QLabel("Personal Finance Tracker", self)
        self.T_income = QLabel("Total Income:", self)
        self.T_income_value = QLabel("0.00", self)
        self.T_expenses = QLabel("Total Expenses:", self)
        self.T_expenses_value = QLabel("0.00", self)
        self.N_savings = QLabel("Net Saving:", self)
        self.N_savings_value = QLabel("0.00", self)

        self.Add_trns_button = QPushButton("Add New Transaction", self)
        self.category_button = QPushButton("View Category Breakdown", self)
        self.chart_button = QPushButton("View Spending Chart", self)

        self.trns_note = QLabel("No Transactions Yet!", self)

        self.filter_label = QLabel("Filter/Sort:")

        self.filter_combo = QComboBox()
        self.filter_combo.addItems([
            "All Transactions",
            "Income Only",
            "Expense Only",
            "Sort by Date(Newest First)",
            "Sort by Highest(Highest First)",
        ])

        self.transaction_table = QTableWidget()
        self.transaction_table.setColumnCount(5)
        self.transaction_table.setHorizontalHeaderLabels(["Date", "Type", "Category", "Amount", "Note"])
        self.transaction_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.transaction_table.setSelectionBehavior(QTableWidget.SelectRows)

        self.stats_label = QLabel("Statistics", self)
        self.avg_transaction_label = QLabel("Average transaction", self)
        self.avg_transaction_value = QLabel("0.00", self)
        self.max_expense_label = QLabel("Highest Expense", self)
        self.max_expense_value = QLabel("0.00", self)
        self.min_expense_label = QLabel("Lowest Expense", self)
        self.min_expense_value = QLabel("0.00", self)

        self.initUI()

    def initUI(self):
        self.setWindowTitle("Personal Finance Tracker")
        self.resize(500, 850)

        container = QWidget()
        vbox = QVBoxLayout(container)

        vbox.addWidget(self.hdline)
        
        hbox1 = QHBoxLayout()
        hbox1.addWidget(self.T_income)
        hbox1.addWidget(self.T_income_value)

        vbox.addLayout(hbox1)

        hbox2 = QHBoxLayout()
        hbox2.addWidget(self.T_expenses)
        hbox2.addWidget(self.T_expenses_value)

        vbox.addLayout(hbox2)

        hbox3 = QHBoxLayout()
        hbox3.addWidget(self.N_savings)
        hbox3.addWidget(self.N_savings_value)

        vbox.addLayout(hbox3)

        vbox.addWidget(self.Add_trns_button)
        vbox.addWidget(self.trns_note)

        filter_hbox = QHBoxLayout()
        filter_hbox.addWidget(self.filter_label)
        filter_hbox.addWidget(self.filter_combo)

        vbox.addLayout(filter_hbox)

        vbox.addWidget(self.transaction_table)

        vbox.addWidget(self.category_button)
        vbox.addWidget(self.chart_button)


        vbox.addWidget(self.stats_label)

        hbox4 = QHBoxLayout()
        hbox4.addWidget(self.avg_transaction_label)
        hbox4.addWidget(self.avg_transaction_value)

        vbox.addLayout(hbox4)
        
        hbox5 = QHBoxLayout()
        hbox5.addWidget(self.max_expense_label)
        hbox5.addWidget(self.max_expense_value)

        vbox.addLayout(hbox5)

        hbox6 = QHBoxLayout()
        hbox6.addWidget(self.min_expense_label)
        hbox6.addWidget(self.min_expense_value)

        vbox.addLayout(hbox6)

        self.setLayout(vbox)

        self.hdline.setAlignment(Qt.AlignCenter)

        self.hdline.setObjectName("hdline")
        self.T_income_value.setObjectName("income_val")
        self.T_expenses_value.setObjectName("expense_val")
        self.N_savings_value.setObjectName("saving_val")
        self.Add_trns_button.setObjectName("Add_trns_button")
        self.stats_label.setObjectName("stats_header")
        self.filter_label.setObjectName("filter_lbl")
        self.avg_transaction_value.setObjectName("stat_val")
        self.max_expense_value.setObjectName("stat_val")
        self.min_expense_value.setObjectName("stat_val")        
        self.load_StyleSheet()

        self.Add_trns_button.clicked.connect(self.add_transaction)
        self.category_button.clicked.connect(self.show_category_breakdown)
        self.filter_combo.currentTextChanged.connect(self.update_date_filter)
        self.chart_button.clicked.connect(self.show_chart)

    def load_StyleSheet(self):
        try:
            with open("PersonalFinanceTracker\PersonalFinanceTracker.css", "r") as sty:
                self.setStyleSheet(sty.read())
        except:
            print("PersonalFinanceTracker.css file not found!")

    def add_transaction(self):
        dialog = add_transaction_dilog(self)

        if dialog.exec_() == QDialog.Accepted:
            amount = dialog.amount_input.text()
            category = dialog.Category_combo.currentText()
            date = dialog.select_date.date().toString("MM/dd/yyyy")
            note = dialog.note_input.text()

            if dialog.income_radio_button.isChecked():
                transaction_type = "Income"
            else:
                transaction_type = "Expense"

            if not amount:
                QMessageBox.warning(self, "Error", "Please enter an amount!")
                return
            
            transaction = {
                'type': transaction_type,
                'amount': float(amount),
                'category': category,
                'date': date,
                'note': note
            }

            self.transactions.append(transaction)
            self.amounts = np.append(self.amounts, transaction['amount'])
            self.types = np.append(self.types, transaction['type'])
            self.categories = np.append(self.categories, transaction['category'])

            self.update_totals()
            self.update_transaction_note()
            self.update_transaction_table()
            self.update_statistics()

    def update_totals(self):
        if len(self.amounts) == 0:
            total_income = 0
            total_expense = 0
        else:
            income_mask = self.types == "Income"

            total_income = np.sum(self.amounts[income_mask])

            expense_mask = self.types == "Expense"

            total_expense = np.sum(self.amounts[expense_mask])
        
        net_savings = total_income - total_expense

        self.T_income_value.setText(f"{total_income:.2f}")
        self.T_expenses_value.setText(f"{total_expense:.2f}")
        self.N_savings_value.setText(f"{net_savings:.2f}")

    def update_transaction_note(self):
        count = len(self.transactions)
        if count == 0:
            self.trns_note.setText("No Transactions Yet!")
        elif count == 1:
            self.trns_note.setText("1 Transaction")
        else:
            self.trns_note.setText(f"{count} Transactions")

    def update_transaction_table(self):
        self.transaction_table.setRowCount(0)

        for row, transaction in enumerate(self.transactions):
            self.add_transaction_to_table(row, transaction)

        self.transaction_table.setAlternatingRowColors(True)
        self.transaction_table.resizeColumnsToContents()

    def update_statistics(self):
        if len(self.amounts) == 0:
            average_transaction = 0
            max_expense = 0
            lowest_expense = 0

        else:
            average_transaction = np.mean(self.amounts)

            expense_mask = self.types == "Expense"
            expense_amounts = self.amounts[expense_mask]

            if len(expense_amounts) > 0:
                max_expense = np.max(expense_amounts)
                lowest_expense = np.min(expense_amounts)

            else:
                max_expense = 0
                lowest_expense = 0

        self.avg_transaction_value.setText(f"{average_transaction:.2f}")
        self.max_expense_value.setText(f"{max_expense:.2f}")
        self.min_expense_value.setText(f"{lowest_expense:.2f}")

    def show_category_breakdown(self):
        if len(self.categories) == 0:
            QMessageBox.information(self, "No Data", "No transactions yet!")
            return
            
        unique_categories = np.unique(self.categories)

        message = "Category Breakdown:\n\n"

        for category in unique_categories:
            category_mask = self.categories == category
            category_amounts = self.amounts[category_mask]

            total = np.sum(category_amounts)

            message += f"{category}: {total:.2f}\n"

        QMessageBox.information(self, "Category Breakdown", message)

    def show_chart(self):
        if len(self.categories) == 0:
            QMessageBox.information(self, "No data", "No transactions yet!")
            return
        
        expense_mask = self.types == "Expense"
        expense_amounts = self.amounts[expense_mask]
        expense_categories = self.categories[expense_mask]

        if len(expense_amounts) == 0:
            QMessageBox.information(self, "No Expenses", "No expense transactions to chart yet!")
            return
        
        unique_categories = np.unique(expense_categories)

        category_totals = []

        for category in unique_categories:
            category_mask = expense_categories == category
            total = np.sum(expense_amounts[category_mask])
            category_totals.append(total)

        plt.figure(figsize=(8, 6))
        plt.pie(category_totals, labels=unique_categories, autopct='%1.1f%%', startangle=90)
        plt.title("Spending by Category")
        plt.show()


    def update_date_filter(self, filter_type):
        if filter_type == "All Transactions":
            self.show_all_transactions()

        elif filter_type == "Income Only":
            self.show_income_only()

        elif filter_type == "Expense Only":
            self.show_expense_only()

        elif filter_type == "Sort by Date(Newest First)":
            self.sort_by_date()

        elif filter_type == "Sort by Highest(Highest First)":
            self.sort_by_amount()

    def add_transaction_to_table(self, row, transaction):
        self.transaction_table.insertRow(row)

        date_item = QTableWidgetItem(transaction['date'])
        type_item = QTableWidgetItem(transaction['type'])
        category_item = QTableWidgetItem(transaction['category'])
        amount_item = QTableWidgetItem(f"{transaction['amount']:.2f}")
        note_item = QTableWidgetItem(transaction['note'])
        
        self.transaction_table.setItem(row, 0, date_item)
        self.transaction_table.setItem(row, 1, type_item)
        self.transaction_table.setItem(row, 2, category_item)
        self.transaction_table.setItem(row, 3, amount_item)
        self.transaction_table.setItem(row, 4, note_item)

        if transaction['type'] == 'Income':
            type_item.setForeground(QColor('green'))
            amount_item.setForeground(QColor('green'))
        else:
            type_item.setForeground(QColor('red'))
            amount_item.setForeground(QColor('red'))

    def show_all_transactions(self):
        self.update_transaction_table()

    def show_income_only(self):
        self.transaction_table.setRowCount(0)

        if len(self.types) == 0:
            return
        
        income_mask = self.types == "Income"
        income_indices = np.where(income_mask)[0]

        for row, i in enumerate(income_indices):
            transaction = self.transactions[i]
            self.add_transaction_to_table(row, transaction)

        self.transaction_table.resizeColumnsToContents()

    def show_expense_only(self):
        self.transaction_table.setRowCount(0)

        if len(self.types) == 0:
            return
        
        expense_mask = self.types == "Expense"
        expense_indices = np.where(expense_mask)[0]

        for row, i in enumerate(expense_indices):
            transaction = self.transactions[i]
            self.add_transaction_to_table(row, transaction)

        self.transaction_table.resizeColumnsToContents()

    def sort_by_date(self):
        if len(self.transactions) == 0:
            return
        
        dated_transactions = []
        for transaction in self.transactions:
            date_obj = datetime.strptime(transaction['date'], "%m/%d/%Y")
            dated_transactions.append((date_obj, transaction))

        dated_transactions.sort(key=lambda x: x[0], reverse=True)

        self.transaction_table.setRowCount(0)
        for row, (date_obj, transaction) in enumerate(dated_transactions):
            self.add_transaction_to_table(row, transaction)

        self.transaction_table.resizeColumnsToContents()

    def sort_by_amount(self):
        if len(self.types) == 0:
            return
        
        sorted_indices = np.argsort(self.amounts)[::-1]

        self.transaction_table.setRowCount(0)

        for row, i in enumerate(sorted_indices):
            transaction = self.transactions[i]
            self.add_transaction_to_table(row, transaction)

        self.transaction_table.resizeColumnsToContents()


class add_transaction_dilog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.hdline1 = QLabel("Add Transaction")

        self.radio_type = QLabel("Type:")
        self.income_radio_button = QRadioButton("Income")
        self.expense_radio_button = QRadioButton("Expense")

        self.amount = QLabel("Amount: ")
        self.amount_input = QLineEdit()

        self.note_label = QLabel("Note (Optional): ")
        self.note_input = QLineEdit()

        self.Category_combo = QComboBox()

        self.date_label = QLabel("Date: ")
        self.select_date = QDateEdit()
        self.select_date.setDate(QDate.currentDate())
        self.select_date.setCalendarPopup(True)
        self.select_date.setDisplayFormat("MM/dd/yyyy")

        self.cancel_button = QPushButton("Cancel")
        self.reset_button = QPushButton("Reset")
        self.ok_button = QPushButton("OK")

        validator = QDoubleValidator(0.00, 99999.99, 2)
        validator.setNotation(QDoubleValidator.StandardNotation)
        self.amount_input.setValidator(validator)

        self.setWindowTitle("Add Transaction")
        self.resize(300, 350)

        
        vbox = QVBoxLayout()

        vbox.addWidget(self.hdline1)

        type_hbox = QHBoxLayout()
        type_hbox.addWidget(self.radio_type)
        type_hbox.addWidget(self.income_radio_button)
        type_hbox.addWidget(self.expense_radio_button)

        vbox.addLayout(type_hbox)

        vbox.addWidget(self.Category_combo)

        date_hbox = QHBoxLayout()
        date_hbox.addWidget(self.date_label)
        date_hbox.addWidget(self.select_date)

        vbox.addLayout(date_hbox)

        amount_box = QHBoxLayout()
        amount_box.addWidget(self.amount)
        amount_box.addWidget(self.amount_input)

        vbox.addLayout(amount_box)

        vbox.addWidget(self.note_label)
        vbox.addWidget(self.note_input)

        buttons_hbox = QHBoxLayout()
        buttons_hbox.addWidget(self.cancel_button)
        buttons_hbox.addWidget(self.reset_button)
        buttons_hbox.addWidget(self.ok_button)

        vbox.addLayout(buttons_hbox)

        self.setLayout(vbox)

        self.hdline1.setAlignment(Qt.AlignCenter)

        self.cancel_button.setObjectName("cancel_btn")
        self.reset_button.setObjectName("reset_btn")

        self.income_radio_button.toggled.connect(self.update_category_items)
        self.expense_radio_button.toggled.connect(self.update_category_items)
        self.expense_radio_button.setChecked(True)

        self.update_category_items()
        self.cancel_button.clicked.connect(self.cancel_button_func)
        self.reset_button.clicked.connect(self.reset_button_func)
        self.ok_button.clicked.connect(self.accept)
        
    def update_category_items(self):
        self.Category_combo.clear()

        if self.income_radio_button.isChecked():
            items = ["Salary", "Freelance", "Gift", "Investment", "Other"]
        else:
            items = ["Food", "Rent", "Transport", "Shopping", "Bills", "Other"]
        self.Category_combo.addItems(items)

    def cancel_button_func(self):
        self.reject()

    def reset_button_func(self):
        self.expense_radio_button.setChecked(True)
        self.select_date.setDate(QDate.currentDate())
        self.amount_input.clear()
        self.note_input.clear()



if __name__ == "__main__":
    app = QApplication(sys.argv)
    mainWindow = Main_window()
    mainWindow.show()
    sys.exit(app.exec_())

