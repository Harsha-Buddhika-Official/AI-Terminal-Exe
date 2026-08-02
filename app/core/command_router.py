class CommandRouter:
    """
    Interprets user input from the terminal and decides whether it's
    a built-in command (exit, cls, copy) or should be forwarded to the
    AI. Keeps this dispatch logic out of MainWindow.
    """

    def __init__(self, window, ai_controller):
        self.window = window
        self.ai_controller = ai_controller
        self.ai_mode = False

    def handle(self, user_text: str):
        command = user_text.strip().lower()

        if command == "exit":
            self.window.close()
            return

        if command in ("cls", "clear"):
            self.window.terminal.clear_terminal()
            return

        if command.startswith("copy "):
            self.ai_controller.handle_copy_command(command)
            return

        if self.ai_controller.is_waiting_for_response():
            self.window.terminal.print_output("Still waiting for the previous response...")
            self.window.terminal.show_prompt()
            return

        if not self.ai_mode:
            if command == "start":
                self.ai_mode = True
                self.window.terminal.print_output("Activated. Type your question below.")
                self.window.terminal.show_prompt()
                return

            self.window.terminal.print_output(
                f"'{user_text}' is not recognized as an internal or external command."
            )
            self.window.terminal.show_prompt()
            return

        self.ai_controller.send_prompt(user_text)