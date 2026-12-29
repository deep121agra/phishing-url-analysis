from urls_tools import clean

examples = [
    "https://www.Example.com/",
    "hxxp://login.example[.]xyz/verify?a=1&amp;b=2",
    "http://203.0.113.5/bank/login.php?email=ravi@mail.com",
    "ftp://example.com/file",
    "hello",
]

for url in examples:
    print(clean(url))