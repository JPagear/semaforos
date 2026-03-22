import socket
import sys
import time
import threading

lock = threading.Lock()
lista_semáforos = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8",
                   "C1", "C2", "C3", "C4", "C5", "C6"]
estado_semáforos = "horizontal"
conexões_clientes = {}

#--------------------------------
#--------------------------------
#--------------------------------




#Função determinar_estado
#------------------------
# Esta função, utiliza o parâmetro estado_global
# que será a variável estado_semafóros, é indicado
# qual o estado a retornar a cada semáforo consoante 
# sendo horizontal ou vertical.

def determinar_estado(identificacao, estado_global):
    # Se o tráfego dos cruzamentos está na horizontal.
    if estado_global == "horizontal":
        # Todos os semáforos que devem estar em verde retornam verde.
        # Senão retornam vermelho.
        if identificacao in ["C1", "C3", "C5", "C6", "P1", "P3", "P5", "P7"]:
            return "VERDE"
        else:
            return "VERMELHO"

    # Se o tráfego dos cruzamentos está na vertical.
    elif estado_global == "vertical":
        # Todos os semáforos que devem estar em verde retornam verde.
        # Senão retornam vermelho.        
        if identificacao in ["C2", "C4", "P2", "P4", "P6", "P8"]:
            return "VERDE"
        else:
            return "VERMELHO"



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

        # Valida se o ID está na lista dos semáforos permitidos
        # SE não estiver, fecha o desconecta o cliente.
        if identificacao not in lista_semáforos:
            print(">>ERRO<<\nID do semáforo inválido!")
            client_socket.send("ID Inválido".encode())
            client_socket.close()
            return
        
        # Se estiver dentro da lista de semáforos permitidos, prossegue com as operações.
        else: 
        # Para garantir sincronização, é utilizado o lock antes de
        # se adicionar a conexão ao dicionário conexões_clientes.

            with lock: 
                # SE o ID do semáforo enviado pelo cliente já estiver
                # a ser utilizado no dicionário, a conexão é fechada
                #  e é informado que o ID do semáforo é repetido.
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
                    print(f"Semáforo {identificacao} conectado de {addr}")
    
    # Caso seja encontrado algum erro, a conexão é fechada.
    except Exception as erro:
        print(f">>ERRO<<\nErro com {addr}: {erro}")
        client_socket.close()



#--------------------------------
#--------------------------------
#--------------------------------

#Função mostrar_estado
#------------------------
# Função encarregue de apresentar a informação 
# do estado atual de todos os semáforos conectados ao servidor.


def mostrar_estado():
    print("<----------------------------------------->")
    print("ESTADO DOS SEMÁFOROS")
    print("<----------------------------------------->")

    print(f"Clientes conectados: {len(conexões_clientes)}/14")


    #Função linha_semáforo
    #------------------------
    # Encarregue de juntar a informação 
    # e apresentar-la toda como uma string. 
    # É chamada pela função mostrar_estado.

    def linha_semáforo(identificação):
        # Primeiro, é verificado o estado dos semáforos, se 
        # estão vermelhos ou verdes. Isto é feito por enviar
        # o ID com que o cliente do semáforo se identificou
        # e a variável global estado_semáforos para chamar a 
        # função determinar_estado.

        # Esta variável também é apresentada como VERDE ou VERMELHO
        # dependendo do estado retornado.
        estado = determinar_estado(identificação, estado_semáforos)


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
        if estado == "VERDE":
            ícone = "🟢" 
        else:
            ícone = "🔴"
        
        # A função termina por retornar uma string com toda a informação. 
        return f"Semáforo {identificação} ({tipo:<5}): {estado:<10} [{conectado}] {ícone}"

    # A informação é dividida por cruzamento.
    print("\nCruzamento 1:")

    # Através de um loop for, percorre-se todos os semáforos do primeiro cruzamento.
    for identificação in ["C1", "C2", "C6", "P1", "P2", "P7", "P8"]:
        # Para cada identificação se semáforo, então é chamada a
        # função linha_semáforo para apresentar a informação sobre o semáforo.
        # O mesmo repete-se para o 2º cruzamento. 
        try:
            print(linha_semáforo(identificação))
        except Exception as erro:
            print(f">>ERRO<<\nSemáforo {identificação}: {erro}")

    print("\nCruzamento 2:")
    for identificação in ["C3", "C4", "C5", "P3", "P4", "P5", "P6"]:
        try:
            print(linha_semáforo(identificação))
        except Exception as erro:
            print(f">>ERRO<<\nSemáforo {identificação}: {erro}")



#--------------------------------
#--------------------------------
#--------------------------------

#Função servidor
#------------------------
# Função encarregue de inicializar o servidor e aceitar as conexões.


def servidor():
    global estado_semáforos
    endereço_servidor = "127.0.0.1"
    porta_servidor = 5000
    max_num_semáforos = 14

    # É criado o socket utilizado pelo servidor.
    socket_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
   
    # Permite a reutilização imediata do endereço/porta após o fechamento do servidor
    # Em seguida, o socket é associado ao endereço localhost e à porta 5000, 
    # posto em escuta com uma fila de até 14 clientes.
    socket_servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    socket_servidor.bind((endereço_servidor, porta_servidor))
    socket_servidor.listen(max_num_semáforos)

    print("Servidor à escuta, à espera de 14 semáforos...")
    
    # A variável já_teve_clientes é um simples boolean que começa como Falso.
    # DE forma simples, faz com que o servidor só se se desligue automaticamente 
    # depois de ter tido uma conexão e retornar novamente a 0 clientes.
    já_teve_clientes = False
    


    #Função aceitar_clientes
    #------------------------
    # Função que é executada numa thread separada,
    # é encarregue de aceitar as conexões dos clientes.

    def aceitar_clientes():
        while True:
            client_socket, client_address = socket_servidor.accept()
            # Quando aceita um cliente, é criado um thread que corre
            # a função cliente_conectado para gerir o cliente.
            threading.Thread(target=cliente_conectado, args=(client_socket, client_address)).start()
    
    # Cria uma thread daemon que corre a função aceitar_clientes,
    # isto evita que o servidor fique bloqueado e permita a continuação 
    # das operações.

    threading.Thread(target=aceitar_clientes, daemon=True).start()
    
    # Inicialização do loop principal do servidor em que
    # gere as atualizações períodicas do estado dos semáforos.

    while True:
        # Adquire o lock para aceder ao dicionário conexões_clientes 
        # e a estado_semáforos.
        with lock:
            # SE algum cliente foi conectado ao servidor, então já_teve_clientes
            # torna-se verdadeiro.            
            if len(conexões_clientes) > 0:
                já_teve_clientes = True

            # SE já_teve_clientes for verdadeiro e não existirem nenhum cliente
            # conectado no momento, o servidor encerra.
            if já_teve_clientes and len(conexões_clientes) == 0:
                print("Todos os semáforos desligaram-se. Encerrando o servidor.")
                break
            
            # SE estiverem conectados ao servidor os 14 clientes dos semáforos, 
            # então o servidor começa operações.
            if len(conexões_clientes) == 14:
                print(f"\n>>> Atualizando estados (modo: {estado_semáforos.upper()})")

                # Percorre a lista lista_semáforos e se ele encontra-se
                # dentro do dicionário conexões_clientes, ou seja, encontra-se
                # conectado, então acede ao dicionário, buscando o valor (ou seja, a informação do socket do cliente) 
                # associado ao ID do semáforo e guardando a sob a variável client_socket.
                for identificacao in lista_semáforos:
                    if identificacao in conexões_clientes:
                        client_socket = conexões_clientes[identificacao]
                        try:
                        # É determinado o estado do semáforo e enviado essa informação
                        # ao cliente.
                            estado = determinar_estado(identificacao, estado_semáforos)
                            client_socket.send(estado.encode())
                            print(f"Enviado para {identificacao}: {estado}")
                        except:
                        # Em caso de falha, o cliente é removido do dicionário conexões_clientes
                        # e registado como se ele tivesse-se disconectado.
                            print(f"Falha ao enviar para {identificacao}, removendo...")
                            client_socket.close()
                            del conexões_clientes[identificacao]

                # Finalmente, é apresentado o estado atualizado de todos os semáforos na consola.
                mostrar_estado() 
                # Depois de apresentar os dados, é alterado o estado dos semáforos para
                # permitir o tráfego horizontalmente ou verticalmente.
                if estado_semáforos == "horizontal":
                    estado_semáforos = "vertical"
                else:
                    estado_semáforos = "horizontal"
            # Caso algum cliente se desconecte, o servidor fica a aguardar os 14 clientes.
            else:
                print(f"Aguardando semáforos: {len(conexões_clientes)}/14")
        
        # Pausa o loop principal por 10 segundos antes da próxima iteração.
        # Controla a frequência de verificação e atualização.
        time.sleep(10)

servidor()