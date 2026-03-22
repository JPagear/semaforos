import socket
import sys


def cliente_semáforo(identificacao):
    endereço_distribuidor = '127.0.0.1'
    porta_distribuidor = 4000
    print(f"[{identificacao}] Conectando ao distribuidor...")
    try:
        conexão_distribuidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  
        conexão_distribuidor.connect((endereço_distribuidor, porta_distribuidor))
        conexão_distribuidor.sendall(identificacao.encode()) 
        resposta_distribuidor = conexão_distribuidor.recv(1024).decode()
        conexão_distribuidor.close()

        if resposta_distribuidor.startswith("ERRO"):
            print(f"[{identificacao}] {resposta_distribuidor}")
            return
        
        try:
            partes = resposta_distribuidor.split(':')
            servidor_id = partes[0]      
            endereço_servidor = partes[1] 
            porta_servidor = int(partes[2]) 
            print(f"[{identificacao}] Distribuidor indicou: {servidor_id} ({endereço_servidor}:{porta_servidor})")
        except (IndexError, ValueError):
            print(f"[{identificacao}] >>ERRO<< Resposta inválida do distribuidor: {resposta_distribuidor}")
            return
    except Exception as e:
        print(f"[{identificacao}] >>ERRO<< Falha ao conectar ao distribuidor: {e}")
        return
    print(f"[{identificacao}] Conectando ao {servidor_id}...")


    try:    
        conexão_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        conexão_servidor.connect((endereço_servidor, porta_servidor))
        conexão_servidor.sendall(identificacao.encode())
        print(f"[{identificacao}] Conectado ao {servidor_id}. A aguardar comandos...")
        contador = 0
        while True:
            estado = conexão_servidor.recv(1024).decode()
            if not estado:
                contador += 1 
                print(f"[{contador}] - [{identificacao}] Conexão encerrada pelo {servidor_id}.")
                break 
            contador += 1
            print(f"[{contador}] - [{identificacao}] Estado recebido do {servidor_id}: {estado}")
    except Exception as e:
        print(f"[{contador if 'contador' in locals() else 0}] - [{identificacao}] >>ERRO<< no cliente: {e}")
    finally:
        conexão_servidor.close()


if len(sys.argv) > 1:
        identificacao = sys.argv[1]
else:
        print("Semáforos disponíveis:")
        print("  Carros: C1, C2, C3, C4, C5, C6")
        print("  Peões: P1, P2, P3, P4, P5, P6, P7, P8")
        identificacao = input("Insira a identificação do semáforo: ")

cliente_semáforo(identificacao)

