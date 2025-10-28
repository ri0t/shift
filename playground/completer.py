from typing import List

class AutocompleteInterface:
    def __init__(self) -> None:
        self.options: List[str] = ["apple", "banana", "blueberry", "blackberry", "cherry", "date", "elderberry"]
        self.history: List[str] = []

    def print_options(self, prefix: str) -> None:
        matching_options = [option for option in self.options if option.startswith(prefix)]
        if matching_options:
            print("Possible completions:")
            for i, option in enumerate(matching_options):
                print(f"{i + 1}. {option}")
        else:
            print("No possible completions")

    def get_user_input(self) -> str:
        return input("Enter a fruit name: ")

    def autocomplete(self) -> None:
        while True:
            user_input = self.get_user_input()
            if user_input.lower() == "exit":
                break
            options = [option for option in self.options if option.startswith(user_input)]
            if len(options) > 1:
                self.history.append(user_input)
                self.print_options(user_input)
            elif len(options) == 1:
                print("Complete match found:", options[0])
                return

    def run(self) -> None:
        self.autocomplete()

if __name__ == "__main__":
    interface = AutocompleteInterface()
    interface.run()