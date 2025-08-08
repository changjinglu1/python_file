class Employee:
    def __init__(self,name,id):
        self.name = name
        self.id = id
    
    def print_info(self):
        print(f"Name: {self.name}, ID: {self.id}")

class FullTimeEmployee(Employee):
    def __init__(self,name,id,monthly_salary):
        super().__init__(name, id)
        self.monthly_salary = monthly_salary

    def calculate_monthly_salary(self):
        return self.monthly_salary

class PartTimeEmployee(Employee):
    def __init__(self,name,id,daily_salary,work_days):
        super().__init__(name, id)
        self.daily_salary = daily_salary
        self.work_days = work_days

    def calculate_monthly_salary(self):
        return self.daily_salary * self.work_days
    
li = FullTimeEmployee("li", 1, 15000)
kong = PartTimeEmployee("kong", 2, 100, 20)
li.print_info()
print(f"Full Time Monthly Salary: {li.calculate_monthly_salary()}")
kong.print_info()
print(f"Part Time Monthly Salary: {kong.calculate_monthly_salary()}")