import asyncio
import websockets
import websocket
import json
import socketio

async def listen_to_websocket():
    uri = "wss://fstream.binance.com/stream"
    async with websockets.connect(uri) as websocket:
        print(f"Connected to WebSocket at {uri}")

        # Subscribe to BTCUSDT public streams (trade, ticker, 1m kline)
        subscribe_message = {
            "method": "SUBSCRIBE",
            "params": [
                "btcusdt@trade",        # individual trades
            ],
            "id": 1
        }

        await websocket.send(json.dumps(subscribe_message))
        print("Subscription message sent!")

        try:
            while True:
                message = await websocket.recv()
                data = json.loads(message)
                # print(json.dumps(data, indent=2))  # pretty print JSON
                if data.get("stream") == "btcusdt@trade":
                    print(f"Trade: {data['data']['p']} at {data['data']['T']}")

        except websockets.exceptions.ConnectionClosedOK:
            print("WebSocket connection closed normally.")
        except websockets.exceptions.ConnectionClosedError as e:
            print(f"WebSocket connection closed with error: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

async def process_message(message):
    try:
        if message.startswith("42"):
            # This is a Socket.IO message
            message = message[2:]
        elif message.startswith("40"):
            return
        elif message.startswith("0"):
            print(message)
            return
        data = json.loads(message)
        for item in data[1]:
            if item['symbol'] == 'BTCUSDT':
                print(f"Indexprice: {item['indexPrice']} - HighPrice: {item['highPrice']} - LastPrice: {item['lastPrice']}")
        # print(data)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        print(f"Raw message: {message}")


async def listen_to_websocket_2():
    ws_url = "wss://f-api.bitruth.com/socket.io/?EIO=3&transport=websocket"
    async with websockets.connect(ws_url, ping_interval=30, ping_timeout=10, close_timeout=10) as websocket:
        async for message in websocket:
            await process_message(message)
        

if __name__ == "__main__":
    # asyncio.run(listen_to_websocket())

    asyncio.run(listen_to_websocket_2())