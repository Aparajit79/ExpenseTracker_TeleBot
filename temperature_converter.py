# temperature_converter.py
# A script to convert Celsius to Fahrenheit

def convert_celsius_to_fahrenheit(celsius):
    """Converts a temperature from Celsius to Fahrenheit."""
    return (celsius * 9 / 5) + 32

def main():
    print("=== Celsius to Fahrenheit Converter ===")
    
    # Prompt the user to enter a temperature in Celsius
    user_input = input("Enter temperature in Celsius (°C): ")
    
    try:
        # Convert input string to float
        celsius = float(user_input)
        
        # Perform calculation
        fahrenheit = convert_celsius_to_fahrenheit(celsius)
        
        # Print the result formatted to 2 decimal places
        print(f"\nResult: {celsius}°C is equal to {fahrenheit:.2f}°F")
        
    except ValueError:
        print("Error: Please enter a valid numerical value.")

if __name__ == "__main__":
    main()

# =====================================================================
# TEST CASES & EXAMPLES
# =====================================================================
# Case 1: Freezing Point of Water
#   - Input: 0
#   - Expected Output: 0.00°C is equal to 32.00°F
#
# Case 2: Body Temperature
#   - Input: 37
#   - Expected Output: 37.00°C is equal to 98.60°F
#
# Case 3: Boiling Point of Water
#   - Input: 100
#   - Expected Output: 100.00°C is equal to 212.00°F
#
# Case 4: Negative Temperature
#   - Input: -40
#   - Expected Output: -40.00°C is equal to -40.00°F
#
# Case 5: Invalid Input
#   - Input: "abc"
#   - Expected Output: Error: Please enter a valid numerical value.
# =====================================================================
