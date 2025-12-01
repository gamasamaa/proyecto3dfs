alejandro gamaliel reyes santos
proyecto 3 dfs

reset.py
exclusivamente era para mi conveniencia durante hacer el proyecto, borrar el dfs.db y creaba una nueva

reguser.py
para manejo y creación de las cuentas como parte del dfs, hay que tener permiso para poder trabajar en el dfs
con reguser.py se registra el usuario primero para poder trabajar
puedes registrar usuarios nuevos, ver lsita de usuarios, borrar usuarios, para registrar usuarios no necesitas verificacion primero
pero para ver lista de usuarios o borrar, primero tiene que tener cuenta. sigue en un while loop hasta que le des x para cerrar

en Packet.py no cambie nada lo use plug and play

en meta-data.py se añadieron funciones para manejar los comandos reg, put, get, dblks, list. se manejan con la clase del tcp handler
y luego cada cmd tiene su función

en mds_db.py deje todo la que ya estaba en terminos de manejo de la base de dato, pero añadí la funciones necesarias para manejar la tabla
de los usuarios y sus passwords

ls.py pide la lista de files que se encuentran en el dfs, tienes que hacer validation primero para que te deje hacer el ls

el data-node se desarollo para que tan pronto se levantara se registre con el metadata server y despues abre su propia tcpserversocket 
para poder comunicarse con los clientes para manejo de data. trabaja con uuids para manetener cuenta de las partes de los files que contiene
esos uuids despues de put se le devuelven al copy client para que el cleitn se lo envie al server para que el inode se quede con la cuenta 
de donde esta que

en createdb.py añadí la creación de la tabla de usuarios con sus passwords

copy.py dependiendo de los arguemntos que se le den en el command line, se determina si es un copy from o un copy to
despues hace las conexiones (dependiendo si es copy from o copy to) para comunicarse con el meta data server para recuperar la lista de nodos y luego comunicarse
con los nodos, en el caso de que este pidiendo la información de los ndos cuando es un copy from
en el caso de copy to se comunica primero con el server para pedir la lista de nodos dispobibles que despues el copy cliente se comunica con los nodos
le envia la data a los ndoso, los nodos devuelven los uuid de las partes, el copy cliente prepara el tuple que tiene el nombre del file, mas la lista de nodos
donde esta almacenada la información 

referencias
w3schools, geeksforgeeks, stackoverflow para general python stuff 
python.org para socket y socket servers, y sqlite3
documentación de sqlite3
fotos de gatos del internet (sorry cheo, creo que prefieres los perros)
en reddit fue que encontre lo de getpass para que no se vea lo del password