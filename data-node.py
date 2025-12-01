###############################################################################
#
# Filename: data-node.py
# Author: Jose R. Ortiz alejandro gamaliel reyes santos
#
# Description:
# 	data node server for the DFS
#

from Packet import *

import sys
import socket
import socketserver
import uuid
import os.path

def usage():
	print ("""Usage: python %s <server> <port> <data path> <metadata port,default=8000>""" % sys.argv[0]) 
	sys.exit(0)


def register(meta_ip, meta_port, data_ip, data_port): #funcion para registrarse con el metadata server tan pronto se prende
	"""Creates a connection with the metadata server and
	   register as data node
	"""
	sock = socket.socket()
	sock.connect((meta_ip, meta_port))

	try:
		response = "NAK"
		sp = Packet()
		while response == "NAK":
			sp.BuildRegPacket(data_ip, data_port) #build reg pack
			sock.sendall(sp.getEncodedPacket().encode()) # enviar reg pack
			response = sock.recv(1024).decode() #respuesta del meta data server del reg pack

			if response == "ACK": # casos segun la respuesta
				print("Registered successfully")

			if response == "DUP":
				print("Duplicate Registration")

			if response == "NAK":
				print("Registratation ERROR")
		
	finally:
		sock.close()
	

class DataNodeTCPHandler(socketserver.BaseRequestHandler): # tcp socketserver hereda de baserequesthandler, se desarrolla mas para poder manejar lo que sea necesario

	def handle_put(self, p): #manejo de que se quiera copia algo al dfs, con este put realmente se guarda la info

		"""Receives a block of data from a copy client, and 
		   saves it with an unique ID.  The ID is sent back to the
		   copy client.
		"""

		fname, fsize = p.getFileInfo()

		self.request.send("OK".encode())

		blockid = str(uuid.uuid1()) #uuid para cada parte que esta en el nodo

		pname = os.path.join(DATA_PATH, blockid)
		file = open(pname, "wb+") #file nuevo para escribir la parte del file original que le toca a este data node, se abre en write binary
		msg = self.request.recv(1000000) # recibir la info a escribir
		file.write(msg) #se escribe en el nuevo file con uuid de nombre
		file.close() #cerrar nuevo file

		self.request.sendall(blockid.encode()) #le devolvemos el uuid al cliente para que se pueda organizar
		
	def handle_get(self, p): # para manejar que le pida copiar un file from dfs
		
		blockid = p.getBlockID() # uuid para saber que enviarle al cliente
		pname = os.path.join(DATA_PATH, blockid)
		file = open(pname, "rb") # leer info que se va a enivar
		self.request.sendfile(file) #se envia el file
		
	def handle(self): #handle global para get y put
		msg = self.request.recv(1024) #recibir cmd
		print(msg, type(msg))

		p = Packet()
		p.DecodePacket(msg)

		cmd = p.getCommand() # sacar cmd del pack
		if cmd == "put": #cmd para copy to dfs
			self.handle_put(p)

		elif cmd == "get":#cmd para copy from dfs
			self.handle_get(p)
		

if __name__ == "__main__":

	META_PORT = 8000 #default
	if len(sys.argv) < 4:
		usage()

	try:
		HOST = sys.argv[1]
		PORT = int(sys.argv[2])
		DATA_PATH = sys.argv[3]

		if len(sys.argv) > 4:
			META_PORT = int(sys.argv[4]) #por si quieres usar uno diferente del default

		
		if not os.path.isdir(DATA_PATH):
			os.makedirs(DATA_PATH) # para crear directorio para que el nodo guarde datos, lo uso para este ambiente academico por conveniencia del proyecto
	except:							# se que en un real world scenario, esto seria un weak point para la consideración de cyberseguridad y crack este funcionamiento
		usage()

	
	register("localhost", META_PORT, HOST, PORT) #registro automatico de nodo
	server = socketserver.TCPServer((HOST, PORT), DataNodeTCPHandler) #crea su tcp socket server 

	# Activate the server; this will keep running until you
	# interrupt the program with Ctrl-C
	server.serve_forever()
