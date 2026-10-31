from meta import CAPTION_MAX, caption, due, is_reel

c = caption("Title", "First para.\n\n0:00 Intro", ["prompt caching", "claude", "ai", "llm", "api", "extra"])
assert c == "Title\n\nFirst para.\n\n#PromptCaching #Claude #Ai #Llm #Api", c
assert len(caption("T", "x" * 5000, [])) == CAPTION_MAX
assert is_reel({"portrait": True, "duration": 43.4})
assert not is_reel({"portrait": True, "duration": 111})
assert not is_reel({"portrait": False, "duration": 40})
assert isinstance(due(), list)
print("ok")
