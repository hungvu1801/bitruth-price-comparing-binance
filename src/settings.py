EXCHANGES = {
    "binance": {
        "name": "BINANCE",
        "template_url": "https://www.binance.com/en/futures/{symbol}USDT",
        "socket_url": "wss://fstream.binance.com:9443/ws/{symbol}usdt@trade",
        "color": "#F0B90B"
    },
    "bitruth": {
        "name": "BITRUTH",
        "template_url": "https://future.bitruth.com/futures/USD_M/{symbol}USDT",
        "socket_url": "wss://fstream.binance.com:9443/ws/{symbol}usdt@trade",
        "color": '#FF6B6B'
    },
    "blockfin": {
        "name": "BLOCKFIN",
        "template_url": "https://blockfin.com/futures/{symbol}-USDT",
        "socket_url": "wss://fstream.binance.com:9443/ws/{symbol}usdt@trade",
        'color': '#0052FF'
    }
}