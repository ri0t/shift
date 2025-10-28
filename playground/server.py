from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter

def main():
    verbs = ['look', 'move', 'take']
    verb_completer = WordCompleter(verbs, ignore_case=True)
    session = PromptSession()
    user_input = ""

    while user_input != 'quit':
        user_input = session.prompt('> ', completer=verb_completer)
        print(f"You entered: {user_input}")

if __name__ == "__main__":
    main()