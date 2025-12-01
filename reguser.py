#alejandro gamaliel reyes santos
#para registrar los usuarios para que puedan hacer trabajo en la base de datos
from mds_db import *
import getpass
import sys

db = mds_db("dfs.db") #conectar a la base de datos para meter el usuario a la tabla de usuarios
db.Connect()
control = ""

while control != "x": #looping para seguir añadiendo usuarios si quieres
    control = input("r para registrar un usuario nuevo, l para ver lista de usuarios existentes, b para borrar usuario, x para salir: ")
    match control:
        case "r": #registrar el usuario, este funciones se añadieron a mds_db.py
            if db.RegisterUser():
                print("Usuario Registrado")
            else:
                print("uh-oh :(")
        case "l":
            if db.Empty(): #primero verificar si no hay usuarios registrados
                print("No hay usuarios registrados")
                continue
            if db.ValidateUser(): #luego verificar si la persona usando el comando tiene un usuario registrado para poder hacer trabajo
                lista = db.UserList()
                for i in range(len(lista)):
                    print(lista[i][0]) # era mas como para ver que funcionara no se usa en el programa
        case "b":
            if db.ValidateUser(): #para borrar usuarios primero valida que se alguien que tiene cuenta
                name = input("Nombre de usuario para borrar: ")
                if db.DeleteUser(name):
                    print("usuario borrado exitosamente")
                else:
                    print("usuario no borrado")
        case "x": #cerrar
            print("Adios")