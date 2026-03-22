import socket
import sys
import time
import threading







lock = threading.Lock()
lista_semáforos = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8",
                   "C1", "C2", "C3", "C4", "C5", "C6"]
estado_semáforos = "horizontal"
conexões_servidores = {}
semáforos_por_servidor = {
    "SERVIDOR_1": ["C1", "C2", "P1", "P2", "P3"],
    "SERVIDOR_2": ["C3", "C4", "P4", "P5", "P6"],
    "SERVIDOR_3": ["C5", "C6", "P7", "P8"]
}

def determinar_estado(identificacao, estado_global): 
    if estado_global == "horizontal":        
        if identificacao in ["C1", "C3", "C5", "C6", "P1", "P3", "P5", "P7"]:
            return "VERDE"
        else:
            return "VERMELHO" 
    elif estado_global == "vertical":      
        if identificacao in ["C2", "C4", "P2", "P4", "P6", "P8"]:
            return "VERDE"
        else:
            return "VERMELHO"


def servidor_conectado(server_socket, addr):
    try:
        identificacao = server_socket.recv(1024).decode()
        servidores_esperados = ["SERVIDOR_1", "SERVIDOR_2", "SERVIDOR_3"]
        if identificacao not in servidores_esperados:
            print(f">>ERRO<<\nID do servidor `{identificacao}` inválido de {addr}!")
            server_socket.send("ID Inválido".encode())
            server_socket.close()

            return
        with lock: 
            if identificacao in conexões_servidores:
                print(f">>ERRO<<\nServidor {identificacao} já conectado de {addr}!")
                server_socket.send("ID Repetido.".encode())
                server_socket.close()
                return
            else:
                conexões_servidores[identificacao] = server_socket
                print(f"Servidor {identificacao} conectado de {addr}")
    except Exception as erro:
        print(f">>ERRO<<\nErro ao lidar com servidor {addr}: {erro}")
        server_socket.close()


def mostrar_estado():
    print("<----------------------------------------->")
    print("ESTADO DOS SEMÁFOROS (GESTOR)")
    print("<----------------------------------------->")
    print(f"Servidores conectados: {len(conexões_servidores)}/3")
    
    def estado_linha(id_semaforo):
        estado_atual_semaforo = determinar_estado(id_semaforo, estado_semáforos)
        servidor_responsavel = None
        for servidor_id, semaforos_lista in semáforos_por_servidor.items():
            if id_semaforo in semaforos_lista:
                servidor_responsavel = servidor_id
                break
        if id_semaforo.startswith("C"): 
            tipo = "Carro"
        else:
            tipo = "Peão"

        if servidor_responsavel and servidor_responsavel in conexões_servidores:
            conectado_char = "✓"
        else:
            conectado_char = "✗"

        if estado_atual_semaforo == "VERDE":
            icone = "🟢"
        else:
            icone = "🔴"
        return f"  Semáforo {id_semaforo} ({tipo:<5}): {estado_atual_semaforo:<10} [{conectado_char}] {icone} (Servidor: {servidor_responsavel})"
    print("\nCruzamento 1:")
    for id_semaforo in ["C1", "C2", "C6", "P1", "P2", "P7", "P8"]:
        try:
            print(estado_linha(id_semaforo))
        except Exception as e:
            print(f"  >>ERRO<< Ao mostrar estado do Semáforo {id_semaforo}: {e}")
    print("\nCruzamento 2:")
    for id_semaforo in ["C3", "C4", "C5", "P3", "P4", "P5", "P6"]:
        try:
            print(estado_linha(id_semaforo))
        except Exception as e:
            print(f"  >>ERRO<< Ao mostrar estado do Semáforo {id_semaforo}: {e}")
    print("<----------------------------------------->\n")



def gestor():
    global estado_semáforos
    endereço_gestor = "127.0.0.1"  
    porta_gestor = 6000           
    max_num_servidores = 3        
    socket_gestor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    socket_gestor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    socket_gestor.bind((endereço_gestor, porta_gestor))
    socket_gestor.listen(max_num_servidores)
    print("Gestor à escuta, à espera de 3 servidores...")
    já_teve_servidores = False

    def aceitar_servidores():
        while True:
            server_socket, server_address = socket_gestor.accept()
            threading.Thread(target=servidor_conectado, args=(server_socket, server_address)).start()
    threading.Thread(target=aceitar_servidores, daemon=True).start()
    while True:
        with lock:
            if len(conexões_servidores) > 0:
                já_teve_servidores = True
            if já_teve_servidores and len(conexões_servidores) == 0:
                print("Todos os servidores desligaram-se. Encerrando o gestor.")
                break 
            if len(conexões_servidores) == 3:
                print(f"\n>>> Atualizando estados (modo: {estado_semáforos.upper()})")
                for servidor_id, server_socket in list(conexões_servidores.items()):
                    try:
                        semaforos_servidor = semáforos_por_servidor.get(servidor_id, [])
                        estados_mensagem = {}
                        for semaforo_id in semaforos_servidor:
                            estado = determinar_estado(semaforo_id, estado_semáforos)
                            estados_mensagem[semaforo_id] = estado
                        import json
                        mensagem_json = json.dumps(estados_mensagem)
                        server_socket.send(mensagem_json.encode())
                        print(f"Enviado para {servidor_id}: {estados_mensagem}")
                    except:
                        print(f">>ERRO<<\nFalha ao enviar para {servidor_id}, removendo...")
                        server_socket.close()
                        del conexões_servidores[servidor_id]

                mostrar_estado()
                if estado_semáforos == "horizontal":
                    estado_semáforos = "vertical"
                else:
                    estado_semáforos = "horizontal"
              

            else:
                print(f"Aguardando servidores: {len(conexões_servidores)}/3")
        time.sleep(15)
gestor()

