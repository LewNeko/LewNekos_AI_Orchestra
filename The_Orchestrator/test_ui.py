import time
from ui import (LiveRenderer, render_welcome, render_tool_call,
                render_tool_result, render_notice, render_error)

render_welcome("test", "test")
render_tool_call("read", {"path": "[/tmp]"}, 1)
render_tool_result("ok [/etc]")
render_notice("[/x]")
render_error(ValueError("[/y]"))

r = LiveRenderer()

# spinner, than a long streamed answer
r.on_thinking()
time.sleep(2)
for i in range(80):
    r.on_token(f"- line {i}\n")
    time.sleep(0.05)
r.finalize()

#reuse the same renderer, then interrupt it
r.on_thinking()
time.sleep(1)
r.on_token("second answer, cut off")
time.sleep(1)
r.abort()