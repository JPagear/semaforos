import socket
import sys


#Função cliente_semáforo
#------------------------
# Responsável por esatebelecer a conexão 
# com o servidor por enviar a sua identificação. 
# Também recebe as atualizações do estado do semáforo 
# que são enviadas do servidor.

def cliente_semaforo(identificacao):
    servidor = '127.0.0.1'
    porta = 5000

    try:
        #Começa por criar um socket e ligar-se ao servidor através
        # do endereço localhost e da porta 5000.
        conexão_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        conexão_servidor.connect((servidor, porta))

        # O cliente envia a sua identificação ao servidor
        conexão_servidor.sendall(identificacao.encode())

        print(f"[{identificacao}] Conectado ao servidor. A aguardar comandos...")

        # Criado um contador simples para numerar as mensagens recebidas, assim
        # é mais fácil distinguir a informação que o cliente recebe de cada iteração do loop
        # no servidor.
        contador = 0
        while True:
            # O cliente fica à espera de receber o estado do servidor.
            estado = conexão_servidor.recv(1024).decode()

            # SE for não for retornado nada, é informado que a conexão foi
            # encerrada pelo servidor e quebra o loop.
            if not estado:
                contador += 1
                print(f"[{contador}] - [{identificacao}] Conexão encerrada pelo servidor.")
                break
            contador += 1
            
            # SE for retornado o estado, é imprimido o estado do semáforo, ou seja,
            # se está em VERDE ou  VERMELHO.
            print(f"[{contador}] - [{identificacao}] Estado recebido: {estado}")

    except Exception as error:
        print(f"[{contador}] - [Erro no cliente {identificacao}: {error}")
    finally:
        conexão_servidor.close()

# Verifica se foi fornecido um argumento
# e usa-o como a identificação do semáforo.
# Ex: `python3 cliente.py C1` fará com que `identificacao` seja "C1".
if len(sys.argv) > 1:
    identificacao = sys.argv[1]
else:
# Caso não tenha sido fornecido nenhum argumento, o utilizador
# introduz o ID do semáforo. 
    identificacao = input("Insira a identificação do semáforo (ex: C1, P2): ")

cliente_semaforo(identificacao)