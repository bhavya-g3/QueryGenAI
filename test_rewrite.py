from conversation_memory import rewrite_query

history = [
    {"user": "How many Nike t-shirts are there?", "summary": "Nike has 340 shirts."}
]

print(rewrite_query("Now only show Adidas.", history))