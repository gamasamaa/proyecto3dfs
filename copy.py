###############################################################################
#
# Filename: copy.py
# Author: Jose R. Ortiz and alejandro gamaliel reyes santos
#
# Description:
# 	Copy client for the DFS, tiene copy to dfs, y copy from dfs
#

import socket
import sys
import os.path
import math
from mds_db import *
from Packet import *

def usage():
	print ("""Usage:\n\tFrom DFS: python %s <server>:<port>:<dfs file path> <destination file>\n\tTo   DFS: python %s <source file> <server>:<port>:<dfs file path>""" % (sys.argv[0], sys.argv[0]))
	sys.exit(0)

def copyToDFS(address, fname, path):
	""" Contact the metadata server to ask to copy file fname,
	    get a list of data nodes. Open the file in path to read,
	    divide in blocks and send to the data nodes. 
	"""

	conn = socket.socket() #conectar 
	conn.connect(address)

	file = open(fname, 'rb') #open file object
	fsize = os.path.getsize(fname) #size del file
	filename = os.path.split(fname)
	destfile = os.path.join(path, filename[1]) #file name considerando el dfs path
	h = Packet()
	h.BuildPutPacket(destfile, fsize) #build put packet para enviar al dfs
	conn.sendall(h.getEncodedPacket().encode())

	h = Packet() #helper pack
	response = conn.recv(1024).decode() #recibibir respuesta del server
	conn.close() 
	if response == "DUP": #si el server responde que existe un file con ese nombre en ese path
		print("Duplicado, file ya existe, no se hizo ningun trabajo adicional")
	else:
		h.DecodePacket(response) #si no es dup, este response va a ser la lista de data nodes disponibles
		nodes = h.getDataNodes() #lista de nodes
		file.seek(0) #volver a 0 para estar seguro de no recibir loquera
		idlist = [] #lista que se le va a volver al server
		part = math.ceil(fsize/len(nodes)) #calculo de las partes que se va a dividir el file que hay que enviar
		for i in range(len(nodes)): #la info que se saca del packete, for loop para ir corriendo por la lista de nodos
			addr = nodes[i][0] #addr de nodo que corresponde
			port = nodes[i][1] #port de nodo que corresponde

			connd = socket.socket() #connect a nodo correspondiente
			connd.connect((addr,port))

			h.BuildPutPacket(destfile, fsize) # put packet para el data node
			connd.sendall(h.getEncodedPacket().encode())# enviar

			print(connd.recv(2).decode()) #para impriir el okay que me va a devolver el nodo

			ofs = i * part #calcular el offset para sendfile
			count = min(part, fsize-ofs)#calcular el count para el send file 
			if count < 0: #por si ya no quedaria bytes para enviar
				break
			connd.sendfile(file, ofs, count)#enviar file con el ofs y count calculador

			partename = fname + ".p" + str(i)#era para darle un nombre a las partes como en el dfs illustrated que nos compartieron, pero creo que esto no se uso en ningun punto
			idlist.append((addr, port,connd.recv(1024).decode()))# lista que se le va a enviar al server
		connd.close() #cerrar connection 
		h.BuildDataBlockPacket(destfile,idlist)#datablock packet para que loa maneje el dfs
		connl = socket.socket()
		connl.connect(address) #mismo address del principio del inicial put request asi que se usa el mismo
		connl.sendall(h.getEncodedPacket().encode())
	
	
def copyFromDFS(address, fname, path):
	""" Contact the metadata server to ask for the file blocks of
	    the file fname.  Get the data blocks from the data nodes.
	    Saves the data in path.
	"""

	conn = socket.socket()
	conn.connect(address)
	h = Packet()
	h.BuildGetPacket(fname) #get packet para el server
	conn.sendall(h.getEncodedPacket().encode())
	msg = conn.recv(1024).decode() #recibimos respuesta del server para saber de que nodos se busca la data
	h = Packet()
	h.DecodePacket(msg)
	nodes = h.getDataNodes()
	file = open(path, "ab+")#se abre file object nuevo, se abre en forma append binary para manipular la data en byte
	for i in range(len(nodes)): #para recorrer la lista de ndos
		addr = nodes[i][0]
		port = nodes[i][1]
		connd = socket.socket()
		connd.connect((addr, port))
		h = Packet()
		h.BuildGetDataBlockPacket(nodes[i][2]) #get data block pack a los ndoso conteniendo el uuid
		connd.sendall(h.getEncodedPacket().encode())
		content = connd.recv(10000000) #recbir la data del nodo
		file.write(content)#se escribe en forma append, va en orden segun la lista
	file.close() #cerrar file

if __name__ == "__main__":
#	client("localhost", 8000)
	db = mds_db("dfs.db")
	db.Connect()
	hackerman = 0
	if len(sys.argv) < 3:
		usage()

	file_from = sys.argv[1].split(":")#separar los file from y file to correctamente
	file_to = sys.argv[2].split(":")

	if len(file_from) > 1:#con esto se decide si es un copy from o un copy to, en este caso es from
		ip = file_from[0]
		port = int(file_from[1])
		from_path = file_from[2]
		to_path = sys.argv[2]

		if os.path.isdir(to_path):
			print ("Error: path %s is a directory.  Please name the file." % to_path)
			usage()
		if not db.isBruteForce(): #validación de tener cuenta y que no se le haga un bruto force
			copyFromDFS((ip, port), from_path, to_path)

	elif len(file_to) > 2: #para decidir entre copy from o copy to, este caso copy to
		ip = file_to[0]
		port = int(file_to[1])
		to_path = file_to[2]
		from_path = sys.argv[1]

		if os.path.isdir(from_path):
			print("Error: path %s is a directory.  Please name the file." % from_path)
			usage()

		if not db.isBruteForce(): # para que no se le haga bruto force
			copyToDFS((ip, port), from_path, to_path) # se hace el copy