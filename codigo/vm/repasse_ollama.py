# Repasse TCP na vm034: o contêiner (rede Docker) alcança 172.22.0.1:11435, que leva ao
# túnel reverso em 127.0.0.1:11436 (→ Ollama do radha-pc na rede local da autora).
# O sshd da vm034 tem GatewayPorts=no, então o túnel só escuta no loopback do host.
import asyncio, sys
OUVE, DESTINO = ("172.22.0.1", 11435), ("127.0.0.1", 11436)

async def bombear(r, w):
    try:
        while True:
            dados = await r.read(65536)
            if not dados:
                break
            w.write(dados)
            await w.drain()
    finally:
        w.close()

async def atender(r1, w1):
    try:
        r2, w2 = await asyncio.open_connection(*DESTINO)
    except OSError:
        w1.close(); return
    await asyncio.gather(bombear(r1, w2), bombear(r2, w1), return_exceptions=True)

# Python 3.6 na vm034: sem asyncio.run nem Server.serve_forever.
loop = asyncio.get_event_loop()
loop.run_until_complete(asyncio.start_server(atender, *OUVE))
print("repasse", OUVE, "->", DESTINO, flush=True)
loop.run_forever()
