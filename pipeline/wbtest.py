import asyncio, edge_tts

async def main():
    c = edge_tts.Communicate(
        "What if a countdown makes you spend?",
        "en-US-AndrewNeural",
        boundary="WordBoundary",
    )
    ev = [x for x in [y async for y in c.stream()] if x["type"] == "WordBoundary"]
    print("word events:", len(ev))
    for e in ev[:5]:
        print(e)

asyncio.run(main())
