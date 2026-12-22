# This init block runs in a temporary SDK lint project. No game data.
init 900 python hide:
    import json
    import os
    with open(os.path.join(config.gamedir, "input.json"), encoding="utf-8") as src:
        keys = json.load(src)
    steps, stack, past = [], ["play"], []
    line_id, quick = 0, None
    for key in keys:
        panel, action = stack[-1], "blocked"
        if panel == "hidden" and key in ("tap", "back"):
            stack.pop()
            action = "restore_text"
        elif panel == "bar_off" and key == "old_toolbar_tap":
            stack.pop()
            action = "wake"
        elif key == "back" and panel in ("menu", "settings"):
            stack.pop()
            action = "close"
        elif panel == "menu" and key == "settings":
            stack.append(key)
            action = "open"
        elif panel == "play":
            if key == "hide":
                stack.append("hidden")
                action = "hide_text"
            elif key == "bar_timeout":
                stack.append("bar_off")
                action = "auto_hide"
            elif key == "menu":
                stack.append("menu")
                action = "open"
            elif key == "tap":
                past.append(line_id)
                line_id += 1
                action = "advance"
            elif key == "qsave":
                quick = (line_id, tuple(past))
                action = "saved"
            elif key == "qload":
                if quick is None:
                    action = "empty"
                else:
                    line_id, old_past = quick
                    past = list(old_past)
                    action = "loaded"
            elif key == "skip":
                # This example starts the current line as unread.
                action = "stop_unread"
        steps.append([key, action, line_id, stack[-1], len(past)])
    with open(os.path.join(config.gamedir, "result.json"), "w", encoding="utf-8") as out:
        json.dump({"steps": steps}, out)

label start:
    return
