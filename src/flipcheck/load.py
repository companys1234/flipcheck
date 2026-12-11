import random

def background_requests(seed=42):
    rng=random.Random(seed)
    while True:
        length=rng.choice([8,64,256,768])
        words=' '.join(rng.choices(['river','forest','science','music','history','planet'],k=length))
        yield f'Write a short explanation connecting these words: {words}',rng.choice([32,64,128])
