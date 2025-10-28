import inquirer
import logging


logger = logging.getLogger(__name__)

def get_default_options() -> dict:
    options = {
            'classic': ['Autocomplete', 'Colors', 'Autolook'],
            'images': 'Blocky',
            'debug': []
        }
    return options

def get_options(options, debug=False):
    logger.debug(f"Options: {options}, {debug}")
    if options is None:
        options = get_default_options()

    questions = [
        inquirer.Checkbox(
            'classic',
            message="Disable features for a more classic gameplay",
            choices=['Autocomplete', 'Colors', 'Autolook'],
            default=options['classic']
            ),
        inquirer.List(
            'images',
            message="Configure image display",
            choices=['No images', 'Blocky', 'Full Resolution'],
            default=options['images']
            ),
    ]
    if debug is True:
        questions.append(inquirer.Checkbox(
            'debug',
            message="Enable debugging tools",
            choices=['Debug logging', 'Cheats'],            
            default=options['debug']
            )
        )

    answers = inquirer.prompt(questions)
    return(answers)