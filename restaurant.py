class Restaurant:
    def __init__(self, name, cuisine_type, number_served=0):
        self.name = name
        self.cuisine_type = cuisine_type
        self.number_served = number_served

    def describe_restaurant(self):
        print(f"Restaurant Name: {self.name}")
        print(f"Cuisine Type: {self.cuisine_type}")
        print(f"Number Served: {self.number_served}")

    def open_restaurant(self):
        print(f"{self.name} is now open!")

    def set_number_served(self, number):
        if number >= 0:
            self.number_served = number
        else:
            print("Number served cannot be negative.")

    def increment_number_served(self, additional_served):
        if additional_served > 0:
            self.number_served += additional_served
        else:
            print("Additional served must be positive.")

my_restauarnt = Restaurant('Kongfu', 'Chinese')
my_restauarnt.set_number_served(10)
my_restauarnt.increment_number_served(5)
my_restauarnt.describe_restaurant()
my_restauarnt.open_restaurant()
