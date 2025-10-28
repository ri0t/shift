# Define the ANSI escape codes
ansi_dict = {
    'green': '\033[92m',
    'red_bg': '\033[41m',
    'bold': '\033[1m',
    'underline': '\033[4m',
    'italic': '\033[3m',
    'reset': '\033[0m',
    'reset_green': '\033[39m',  # Reset green
    'reset_red_bg': '\033[49m',  # Reset background
    'reset_bold': '\033[22m',  # Reset bold
    'reset_underline': '\033[24m',  # Reset underline
    'reset_italic': '\033[23m'  # Reset italic
}

# Function to replace tags with ANSI codes
def replace_tags(text):
    parts = []
    style_stack = []

    i = 0
    while i < len(text):
        if text[i] == '[':
            # Find the closing bracket for the tag
            end_tag_index = text.find(']', i)
            if end_tag_index != -1:
                tag_content = text[i + 1:end_tag_index].strip()
                if tag_content.startswith('/'):  # Closing tag
                    tag_name = tag_content[1:].strip()
                    if tag_name in ansi_dict:
                        # Pop the last style from the stack
                        if style_stack and style_stack[-1] == ansi_dict[tag_name]:
                            style_stack.pop()
                        parts.append(ansi_dict['reset'])  # Reset for closing tags
                        # Reapply active styles
                        for active_style in style_stack:
                            parts.append(active_style)
                else:  # Opening tag
                    tags = tag_content.split()
                    for tag in tags:
                        if tag in ansi_dict:
                            parts.append(ansi_dict[tag])
                            style_stack.append(ansi_dict[tag])
                i = end_tag_index + 1
                continue
        
        # If no tag is found, just add the current character
        parts.append(text[i])
        i += 1

    # Final reset at the end to avoid affecting terminal output
    return ''.join(parts) + ansi_dict['reset']

# Example usage
input_text = "[green red_bg bold]This is a test[/bold] more bold red-background text[/red_bg] normal text"
output_text = replace_tags(input_text)
print(output_text)  # Print the output with ANSI codes
