# IF YOU WANT TO CHANGE SOMETHING

    A keyboard shortcut ...... settings\key_bindings.py (DEFAULT_KEYS). Every key runs
                               a slash command, so write the command first
                               (ui\typed_commands.py), then add (key, "/command").
                               End it with " ..." to put it in the typing box
                               instead. ui\shortcuts.py makes the keys. A test
                               refuses a key without a command, or one typing needs.
    A sound .................. ui\sounds.py (SOUND_NOTES)
    How long before a dead connection is noticed ... network\server_connection.py (top of file)
    A default setting ........ settings\settings_store.py (DEFAULT_SETTINGS)
    The default server ....... settings\settings_store.py (DEFAULT_PROFILE)
    What a script may do ..... scripting\mirc_commands.py (each command is cmd_NAME)
    A script $function ....... scripting\mirc_functions.py (each one is fn_NAME, listed in FUNCTIONS)
    What is spoken for an event ... network\irc_events.py
    A CTCP reply ............. network\ctcp.py
    What a DCC offer may be .. network\dcc.py (safe_name, address_problem, RISKY)
    What counts as a link .... protocol\links.py
    How sign in works ........ network\sasl_login.py
    A command for one server . network\connection_commands.py
    A command for the whole program ... ui\typed_commands.py
