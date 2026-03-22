import socket
import sys
import threading
import time


lock = threading.Lock()
servidores_disponíveis = [
    {
        "id": "SERVIDOR_1",
        "endereço": "127.0.0.1",
        "porta": 5001,
        "semáforos": ["C1", "C2", "P1", "P2", "P3"]
    },
    {
        "id": "SERVIDOR_2", 
        "endereço": "127.0.0.1",
        "porta": 5002,
        "semáforos": ["C3", "C4", "P4", "P5", "P6"]
    },
    {
        "id": "SERVIDOR_3",
        "endereço": "127.0.0.1", 
        "porta": 5003,
        "semáforos": ["C5", "C6", "P7", "P8"]
    }
]

contador_distribuição = 0


def encontrar_servidor_para_semáforo(semaforo_id):
    for servidor in servidores_disponíveis:
        if semaforo_id in servidor["semáforos"]:
            return servidor
    return None


def cliente_conectado(client_socket, addr):
    try:
        semaforo_id = client_socket.recv(1024).decode()
        print(f"Cliente {semaforo_id} conectado de {addr}, procurando servidor...")
        servidor_responsável = encontrar_servidor_para_semáforo(semaforo_id)
        if servidor_responsável is None:
            print(f">>ERRO<<\nNenhum servidor encontrado para o semáforo {semaforo_id}")
            client_socket.send("ERRO: Semáforo não reconhecido".encode())
            client_socket.close()
            return

        mensagem_servidor = f"{servidor_responsável['id']}:{servidor_responsável['endereço']}:{servidor_responsável['porta']}"
        client_socket.send(mensagem_servidor.encode())
        print(f"Cliente {semaforo_id} direcionado para {servidor_responsável['id']} ({servidor_responsável['endereço']}:{servidor_responsável['porta']})")
        
        global contador_distribuição
        with lock:
            contador_distribuição += 1
            print(f"Total de clientes direcionados: {contador_distribuição}")
    except Exception as e:
        print(f">>ERRO<<\nErro ao processar cliente {addr}: {e}")
    finally:
        client_socket.close()


def mostrar_estado():
    print("<----------------------------------------->")
    print("ESTADO DO DISTRIBUIDOR")
    print("<----------------------------------------->")
    print(f"Total de clientes direcionados: {contador_distribuição}")
    print("\nServidores disponíveis:")
    for servidor in servidores_disponíveis:
        print(f"  {servidor['id']} ({servidor['endereço']}:{servidor['porta']})")
        print(f"    Semáforos: {', '.join(servidor['semáforos'])}")
    print("<----------------------------------------->\n")


def distribuidor():
    endereço_distribuidor = "127.0.0.1"                              
    porta_distribuidor = 4000                                      
    max_num_clientes = 50             
    socket_distribuidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    socket_distribuidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    socket_distribuidor.bind((endereço_distribuidor, porta_distribuidor))
    socket_distribuidor.listen(max_num_clientes)

    print("Distribuidor à escuta na porta 4000, pronto para direcionar clientes...")
    mostrar_estado()
    já_teve_clientes = False

    def aceitar_clientes():
        nonlocal já_teve_clientes
        while True:
            client_socket, client_address = socket_distribuidor.accept()
            já_teve_clientes = True
            threading.Thread(target=cliente_conectado, args=(client_socket, client_address)).start()
    threading.Thread(target=aceitar_clientes, daemon=True).start()
    
    try:
        while True:
            time.sleep(30)
            if já_teve_clientes:
                print(f"Distribuidor ativo. Total de direcionamentos: {contador_distribuição}")

    except KeyboardInterrupt: 
        print("\nDistribuidor encerrado pelo utilizador.")
    finally: 
        socket_distribuidor.close()
        print("Distribuidor encerrado.")
distribuidor()

