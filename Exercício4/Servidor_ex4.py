import socket
import sys
import time
import threading
import json


lock = threading.Lock()
servidor_id = None
conexão_gestor = None
conexões_clientes = {}
semáforos_esperados = []
estados_semaforos_recebidos = {}

#--------------------------------
#--------------------------------
#--------------------------------

#Função conectar_ao_gestor
#------------------------
# Função encarregue de estabelecer uma conexão com o gestor
# e enviar a identificação do próprio servidor.

def conectar_ao_gestor():
    global conexão_gestor
    try:
        # Configurações de conexão com o gestor.
        endereço_gestor = "127.0.0.1"  
        porta_gestor = 6000

        # Cria o socket para conexão com o gestor e em seguida tenta
        # associar o socket ao endereço e porta respetivos do gestor.
        # Após realizar a conexão com o gestor, o servidor envia o seu ID
        # para se identificar.

        conexão_gestor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        conexão_gestor.connect((endereço_gestor, porta_gestor))

        # Envia a identificação deste servidor para o gestor.
        conexão_gestor.sendall(servidor_id.encode())
        print(f"{servidor_id} conectado ao gestor.")
        return True

    except Exception as error:
        print(f">>ERRO<<\nFalha ao conectar ao gestor: {error}")
        return False



#Função escutar_gestor
#------------------------
# Função encarregue de escutar as mensagens do gestor num thread separado.
# Também escuta as atualizações dos estados dos semáforos enviados pelo gestor.


def escutar_gestor():
    global conexão_gestor
    try:
        while True:
            mensagem = conexão_gestor.recv(4096).decode()
            if not mensagem:
                print(f">>ERRO<<\nConexão com o gestor encerrada.")
                break

            try:
                novos_estados = json.loads(mensagem)

                with lock:
                    # Atualiza os estados locais para o mostrar_estado()
                    estados_semaforos_recebidos.update(novos_estados)

                    # Envia estado a cada cliente ligado
                    for semaforo_id, estado in novos_estados.items():
                        if semaforo_id in conexões_clientes:
                            try:
                                conexões_clientes[semaforo_id].send(estado.encode())
                                print(f"[{servidor_id}] Enviado para {semaforo_id}: {estado}")
                            except:
                                print(f">>ERRO<<\nFalha ao enviar para {semaforo_id}, removendo...")
                                conexões_clientes[semaforo_id].close()
                                del conexões_clientes[semaforo_id]
            except Exception as error:
                print(f">>ERRO<<\nMensagem inválida do gestor: {error}")

    except Exception as error:
        print(f">>ERRO<<\nErro na comunicação com o gestor: {error}")
        conexão_gestor.close()





#--------------------------------
#--------------------------------
#--------------------------------


#Função cliente_conectado
#------------------------
# Lida com as conexões e comunicações dos semáforos clientes..
# É executada num thread separado para cada cliente.


def cliente_conectado(client_socket, addr):
    try:
        # Recebe o ID do semáforo enviado pelo cliente a que se encontra conectado.
        identificacao = client_socket.recv(1024).decode()

        # Valida se o ID recebido do cliente está na lista de semáforos que este servidor deve gerir.
        # SE não estiver, imprime uma mensagem de erro e  comunica com o cliente informando-o 
        # que não é o servidor correto, depois fecha a conexão.
        if identificacao not in semáforos_esperados:
            # Envia uma mensagem de erro de volta para o cliente.
            print(f">>ERRO<<\nSemáforo {identificacao} enviado de {addr} não é gerido por este servidor ({servidor_id})!")
            client_socket.send("Semáforo não é gerido por este Servidor".encode())
            client_socket.close()
            return

        else:
        # Para garantir sincronização, é utilizado o lock antes de
        # se adicionar a conexão ao dicionário conexões_clientes.
            
            with lock:
                # SE o ID do semáforo enviado pelo cliente já estiver
                # a ser utilizado no dicionário, a conexão é fechada
                # e é informado que o ID do semáforo é repetido.
                if identificacao in conexões_clientes:
                    print(f">>ERRO<<\nSemáforo {identificacao} já conectado!")
                    client_socket.send("ID repetido.".encode())
                    client_socket.close()
                    return
                
                # SE o ID do semáforo enviado pelo cliente não estiver
                # a ser utilizado no dicionário, é adicionado uma nova
                # entrada a conexões_clientes que associa a identificação
                # enviada pelo cliente ao socket do cliente.
                # Exemplo: {'C1': <socket.socket...etc)>}}
                else:
                    conexões_clientes[identificacao] = client_socket
                    print(f"Semáforo {identificacao} conectado de {addr} ao {servidor_id}")
    
    # Caso seja encontrado algum erro, a conexão é fechada.
    except Exception as error:
        print(f">>ERRO<<\nErro ao lidar com cliente {addr}: {error}")
        client_socket.close()




#--------------------------------
#--------------------------------
#--------------------------------

#Função mostrar_estado
#------------------------
# Função encarregue de apresentar a informação 
# do estado atual de todos os semáforos conectados ao servidor.



def mostrar_estado():
    print(f"\n<------------------------------------------->")
    print(f"Clientes conectados a este servidor: {len(conexões_clientes)}/{len(semáforos_esperados)}")
    for identificação in semáforos_esperados:
        # A variável tipo indica se o semáforo 
        # é de peões ou de carros.
        if identificação.startswith("C"): 
            tipo = "Carro"
        else:
            tipo = "Peão"
        
        # A variável conectado indica se o semáforo
        # está conectado ou não.
        if identificação in conexões_clientes:
            conectado = "✓"
        else:
            conectado = "✗"
        
        # A variável ícone imprime um emoji com a cor
        # correspondente do que é que o estado retorna.
        estado = estados_semaforos_recebidos.get(identificação)
        if estado == "VERDE":
            ícone = "🟢" 
        else:
            ícone = "🔴"
        print(f"Semáforo {identificação} ({tipo:<5}): {estado:<10} [{conectado}] {ícone}")
    print(f"<------------------------------------------->\n")



#--------------------------------
#--------------------------------
#--------------------------------

#Função servidor
#------------------------
# Função encarregue começar o servidor.


def servidor(id_servidor):
    global servidor_id, semáforos_esperados

    servidor_id = id_servidor

    mapeamento_semaforos = {
        "SERVIDOR_1": ["C1", "C2", "P1", "P2", "P3"],
        "SERVIDOR_2": ["C3", "C4", "P4", "P5", "P6"],
        "SERVIDOR_3": ["C5", "C6", "P7", "P8"]
    }
    semáforos_esperados = mapeamento_semaforos.get(servidor_id, [])

    print(f"{servidor_id} iniciado. Gerindo semáforos: {semáforos_esperados}")

    if not conectar_ao_gestor():
        print(f">>ERRO<<\n{servidor_id} não conseguiu conectar ao gestor. Encerrando.")
        return

    threading.Thread(target=escutar_gestor, daemon=True).start()

    endereço_servidor = "127.0.0.1"
    portas_servidores = {
        "SERVIDOR_1": 5001,
        "SERVIDOR_2": 5002,
        "SERVIDOR_3": 5003
    }
    
    porta_servidor = portas_servidores.get(servidor_id, 5001)
    max_num_clientes = len(semáforos_esperados)

    socket_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    socket_servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    socket_servidor.bind((endereço_servidor, porta_servidor))
    socket_servidor.listen(max_num_clientes)

    print(f"{servidor_id} à escuta na porta {porta_servidor}, à espera de {max_num_clientes} semáforos...")

    já_teve_clientes = False

    def aceitar_clientes():
        while True:
            client_socket, client_address = socket_servidor.accept()
            threading.Thread(target=cliente_conectado, args=(client_socket, client_address)).start()

    threading.Thread(target=aceitar_clientes, daemon=True).start()

    while True:
        with lock:
            if len(conexões_clientes) > 0:
                já_teve_clientes = True

            if já_teve_clientes and len(conexões_clientes) == 0:
                print(f"Todos os semáforos desligaram-se do {servidor_id}. Encerrando o servidor.")
                break

            if len(conexões_clientes) == len(semáforos_esperados):
                print(f"{servidor_id}: Todos os semáforos conectados.")
                mostrar_estado()
            else:
                print(f"{servidor_id}: Aguardando semáforos: {len(conexões_clientes)}/{len(semáforos_esperados)}")

        time.sleep(15)

if len(sys.argv) > 1:
    id_servidor = sys.argv[1]
else:
    id_servidor = input("Digite o ID do servidor (SERVIDOR_1, SERVIDOR_2, SERVIDOR_3): ")
servidor(id_servidor)

