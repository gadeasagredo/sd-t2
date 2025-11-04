# Tarea 2 — Sistemas Distribuidos 2025-2

Autores: Gadea Sagredo y Javier Rascón
Repositorio: sd-t2
Lenguaje: Go (cliente, reservas, registro) + Python (monitoreo)
UTFSM Valparaíso SISTEMAS DISTRIBUIDOS


Proyecto con 4 componentes:
- **cliente/** → envía solicitudes de reservas
- **reservas/** → servicio gRPC con MongoDB
- **registro/** → almacena resultados
- **monitoreo/** → escucha RabbitMQ y notifica

Estructura del proyecto:
sd-t2/
├── cliente/                # Envía solicitudes de reserva por gRPC
│   └── main.go
│
├── reservas/               # Servicio principal (gRPC + MongoDB + RabbitMQ)
│   └── main.go
│
├── registro/               # Guarda reservas exitosas en MongoDB
│   └── main.go
│
├── monitoreo/              # Escucha mensajes de RabbitMQ y notifica al cliente
│   └── app.py
│
├── proto/                  # Definición y código generado del contrato gRPC
│   ├── reservas.proto
│   └── go/
│       ├── reservas.pb.go
│       └── reservas_grpc.pb.go
│
├── scripts/                # Datos de prueba
│   └── reservas.json
│
├── .gitignore
├── go.mod
└── README.md

VMs Asignadas:

VM4: Cliente/ Monitoreo
VM5: Reservas
VM6: Registro

Descripción General:

El sistema simula un servicio distribuido de reservas de restaurante. Los componentes se comunican entre sí mediante gRPC y RabbitMQ:

1. Cliente (VM4) envía las solicitudes de reserva en formato JSON al servicio Reservas (VM5) por gRPC.
2. Reservas (VM5) recibe las solicitudes, busca una mesa disponible en MongoDB, asigna una si puede y envía los resultados a:
    - Registro (VM6) para almacenar las exitosas.
    - RabbitMQ (VM4) para notificar los resultados. 
3. Monitoreo (VM4) escucha la cola de RabbitMQ y muestra los resultados al cliente en tiempo real.

Dependencias por máquina:
- Comunes (todas las VMs):
sudo apt update -y
sudo apt install -y golang-go python3 python3-venv protobuf-compiler

VM4 — Cliente + Monitoreo + RabbitMQ
1. Instalar RabbitMQ:
    sudo apt install -y rabbitmq-server
    sudo systemctl enable rabbitmq-server
    sudo systemctl start rabbitmq-server

2. Crear entorno virtual para monitoreo:
    cd ~/sd-t2/monitoreo
    python3 -m venv venv
    source venv/bin/activate
    pip install grpcio grpcio-tools pika
    deactivate

VM5 — Reservas + MongoDB
1. Instalar MongoDB:
    curl -fsSL https://pgp.mongodb.com/server-6.0.asc | \
    sudo gpg -o /usr/share/keyrings/mongodb-server-6.0.gpg --dearmor

    echo "deb [arch=amd64 signed-by=/usr/share/keyrings/mongodb-server-6.0.gpg] \
    https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/6.0 multiverse" | \
    sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list

    sudo apt update -y
    sudo apt install -y mongodb-org
    sudo systemctl enable mongod
    sudo systemctl start mongod

2. Crear base de datos restaurante y colección mesas:
    mongosh
        use restaurante
db.mesas.insertMany([
      { "id": 1, "capacidad": 2, "tipo": "interior", "fumadores": false, "status": "Disponible" },
      { "id": 2, "capacidad": 4, "tipo": "exterior", "fumadores": false, "status": "Disponible" },
     { "id": 3, "capacidad": 6, "tipo": "interior", "fumadores": true,  "status": "Disponible" },
     { "id": 4, "capacidad": 8, "tipo": "interior", "fumadores": false, "status": "Disponible" },
     { "id": 5, "capacidad": 10, "tipo": "exterior", "fumadores": true, "status": "Disponible" }
    ])
exit

VM6 — Registro
Solo necesita Go y acceso a MongoDB (VM5):
    sudo apt install -y golang-go


Compilación y ejecución
- Reservas (VM5)
    cd sd-t2/reservas
    go build -o reservas
    ./reservas

- Registro (VM6)
    cd sd-t2/registro
    go build -o registro
    ./registro

- Cliente (VM4)
    cd sd-t2/cliente
    go build -o cliente
    ./cliente ../scripts/reservas.json 10.10.30.243:50052

- Monitoreo (VM4)
    cd sd-t2/monitoreo
    source venv/bin/activate
    python3 app.py

Flujo completo

1. El cliente lee scripts/reservas.json y envía solicitudes a reservas
2.  reservas procesa y asigna mesas usando MongoDB
3. registro guarda las reservas exitosas
4. monitoreo recibe los resultados por RabbitMQ y los muestra en pantalla


