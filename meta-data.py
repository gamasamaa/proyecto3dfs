###############################################################################
#
# Filename: meta-data.py
# Author: Jose R. Ortiz, alejandro gamaliel reyes santos
#
# Description:
# 	metadata server usando datanodes
#
###############################################################################

from mds_db import *
from Packet import *
import sys
import socketserver
import socket

def usage():
	print ("""Usage: python %s <port, default=8000>""" % sys.argv[0])
	sys.exit(0)


class MetadataTCPHandler(socketserver.BaseRequestHandler): #esta clase hereda de la clase base, y se desarolla para llevar a cabo la funciones deseadas

	def handle_reg(self, db, p): #para el manejo de los packs de registrar nodos
		"""Register a new client to the DFS  ACK if successfully REGISTERED
			NAK if problem, DUP if the IP and port already registered
		"""
		try: #primero verificar si ya existe este nodo en la tabla
			if db.CheckNode(p.getAddr(), p.getPort()) == None:
				db.AddDataNode(p.getAddr(), p.getPort()) #si no existe se añade
				self.request.sendall("ACK".encode())
			else:
				self.request.sendall("DUP".encode()) # si ya existe se manda el dup
		except:
			self.request.sendall("NAK".encode()) # si ocurre un error diferente

	def handle_list(self, db): # manejar el request de lista en server
		"""Get the file list from the database and send list to client"""
		try:
			temp = Packet()
			temp.BuildListResponse(db.GetFiles()) # respuesta al request
			self.request.sendall(temp.getEncodedPacket().encode())
		except:
			self.request.sendall("NAK".encode()) # por si ocurre algún error	

	def handle_put(self, db, p): # para manejar el colocar un file en server
		"""Insert new file into the database and send data nodes to save
		   the file.
		"""

		name, size = p.getFileInfo() # info del file que esta en el pack
		if db.InsertFile(name, size): # se inserta file al inode
			hp = Packet()
			l = db.GetDataNodes() # buscar lista de data nodes disponibles
			hp.BuildPutResponse(l) # formular pack de respuesta de put para el client para que sepa a donde enviar su info
			self.request.sendall(hp.getEncodedPacket().encode())
			
		else:
			self.request.sendall("DUP".encode()) #si el file ya existe se manda dup para manejar clientside
	
	def handle_get(self, db, p): #para manejar pedir un file
		"""Check if file is in database and return list of
			server nodes that contain the file.
		"""
		size, info = db.GetFileInode(p.getFileName()) # información necesaria para el get response 
		if size: # todo file tiene por lo menos un byte, asi que anything mayor de 0 hace esta condicion true y se envia el get response
			msg = Packet()
			msg.BuildGetResponse(info, size)
			self.request.sendall(msg.getEncodedPacket().encode())
		else:
			self.request.sendall("NFOUND".encode()) #si el size es 0, se manda que no se encontro

	def handle_blocks(self, db, p): # manejo de los data blocks
		"""Add the data blocks to the file inode"""

		name = p.getFileName() # recuperar nombre del file
		db.AddBlockToInode(name, p.getDataBlocks()) # añadimos los uuids asociados al file al inode
	

	def handle(self): #handle global donde se van a manejar los diferentes comandos necesarios

		# Establish a connection with the local database
		db = mds_db("dfs.db")
		db.Connect()

		# Define a packet object to decode packet messages
		p = Packet()

		# Receive a msg from the list, data-node, or copy clients
		msg = self.request.recv(1024)
		print (msg, type(msg))
		
		# Decode the packet received
		p.DecodePacket(msg)
	

		# Extract the command part of the received packet
		cmd = p.getCommand()

		match cmd: #match case dependiendo del comando
			case "reg":#registrar
				self.handle_reg(db, p)
			case "list":#listar
				self.handle_list(db)
			case "put":#poner el server (el copy)
				self.handle_put(db, p)
			case "get": #recuperar hacia mi edge device (copy from dfs)
				self.handle_get(db, p)
			case "dblks": # manejo de dta blocks
				self.handle_blocks(db, p)

		db.Close() # cerrar connection con db

if __name__ == "__main__":
	HOST, PORT = "", 8000
	if len(sys.argv) > 1: #por si no se le especifica el port usa 8000 como default
		try:
			PORT = int(sys.argv[1])
		except:
			usage()
server = socketserver.TCPServer((HOST, PORT), MetadataTCPHandler) # creacion de server con socketserver, requiere el desarrollo de metadataTCPhandler para manejar la comunicacion

    # Activate the server; this will keep running until you
    # interrupt the program with Ctrl-C
server.serve_forever()