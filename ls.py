###############################################################################
#
# Filename: ls.py
# Author: Jose R. Ortiz, alejandro gamaliel reyes santos
#
# Description:
# 	List client for the DFS
# 	te va a pedir el usuario primero para verificar si realmente puedes mirar las cosas
#



import socket
import sys
from Packet import *
from mds_db import * #para el user validation 

def usage():
	print ("""Usage: python %s <server>:<port, default=8000>""" % sys.argv[0])
	sys.exit(0)

def client(ip, port):

	phelp = Packet()
	phelp.BuildListPacket() #build pack de pedir lista
	conn = socket.socket()
	conn.connect((ip, port))
	conn.sendall(phelp.getEncodedPacket().encode()) #enviar pack de pedir lsita

	msg = conn.recv(1024).decode() # recibir respuesta 
	paq = Packet()
	paq.DecodePacket(msg)
	files = paq.getFileArray() # para sacar los files del pack
	for i in range(len(files)): #imprimir los files y sus sizes
		print(files[i][0], " ", files[i][1], " bytes")

if __name__ == "__main__":

	db = mds_db("dfs.db") #conectar al db para validar usuario
	db.Connect()
	if len(sys.argv) < 2:
		usage()

	ip = None
	port = None 
	server = sys.argv[1].split(":") # por si no se especifica port, usa 8000 como default
	if len(server) == 1:
		ip = server[0]
		port = 8000
	elif len(server) == 2:
		ip = server[0]
		port = int (server[1])

	if not ip:
		usage()
	if not db.isBruteForce(): # primero chequea que no esta haciendo mucho intento de entrar 
		client(ip, port) # si logras entrar con tu cuenta puedes pedir la lista
