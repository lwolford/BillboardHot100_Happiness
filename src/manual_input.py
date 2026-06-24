while True:
    input_string = input("Enter a string with line breaks (or type 'exit' to quit): ")

    if input_string.lower() == 'exit':
        break  # Exit the loop if the user enters 'exit'

    input_lines = []
    try:
        while True:
            line = input()
            input_lines.append(line)
    except EOFError:
        pass  # Handle the end of input (Ctrl+D or Ctrl+Z)

    input_string = '\n'.join(input_lines)  # Join the lines into a single string

    result_string = input_string.replace("\n", " ")
    print("String with line breaks removed:")
    print(result_string)