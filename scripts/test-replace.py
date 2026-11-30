s = "a\\r\\\n'"
print(repr(s))
print(repr(s.replace("\\\\r\\\n'", "\\\\r\\\\n'")))
