import tkinter as tk
from tkinter import messagebox
import mysql.connector
import serial
import time
import threading

arduino_port = "COM6"
baud_rate = 9600
arduino = None

def insertarRegistro(nombre, anio):
    try:
        
        conexion = mysql.connector.connect(
            host="localhost",
            user="root",
            password="4321",
            database="Usuario",
            port="3306"
        )

        crsor = conexion.cursor()

        stringQuery = """
        INSERT INTO usuario (nombre,anio )
        VALUES (%s, sysdate())
        """
        valores = (nombre)

        crsor.execute(stringQuery, valores)
        conexion.commit()

        crsor.close()
        conexion.close()

        messagebox.showinfo("error","Registro insertado correctamente")

    except mysql.connector.Error as err:
        messagebox.showerror("err","Error al insertar el registro:\n{err}")

def read_from_arduino():
    global arduino
    while arduino and arduino.is_open:
        try:
            data = arduino.readline().decode().strip()
            if "Temperatura" in data:
                temp_value = data.split(":")[1].strip().split(" ")[0]
                lbTemp.config(text=f"{temp_value}")

            time.sleep(1)
        except Exception as e:
            print(f"Error leyendo datos: {e}")
            break

def conectar():
    global arduino
    try:
        arduino = serial.Serial(arduino_port, baud_rate)
        time.sleep(2)
        lbConection.config(text="Estado: Conectado", fg="green")
        messagebox.showinfo("Conexion", "Conexion establecida.")
        start_reading()
    except serial.SerialException:
        messagebox.showerror("Error", "No se pudo conectar al Arduino. Verifique")

def desconectar():
    global arduino
    if arduino and arduino.is_open:
        arduino.close()
        lbConection.config(text="Estado: Desconectado", fg="red")
        messagebox.showinfo("Conexion", "Conexion terminada.")
    else:
        messagebox.showwarning("Advertencia", "No hay conexion activa.")

def start_reading():
    thread = threading.Thread(target=read_from_arduino)
    thread.daemon = True
    thread.start()

def limpiar_campo():
    tbNombre.delete(0, tk.END)

def guardar_valores():
    nombre = tbNombre.get().strip()

    if not nombre:
        messagebox.showwarning("Advertencia", "Por favor, completa todos los campos antes de guardar.")
        return

    datos = f"Nombres: {nombre}\n"

    limpiar_campo()


viktor = tk.Tk()
viktor.geometry("520x580")
viktor.title("Usuario")


var_genero = tk.IntVar()


lblNombre = tk.Label(viktor, text="Nombre del usuario:")
lblNombre.pack()
tbNombre = tk.Entry(viktor)
tbNombre.pack(pady=5)

lbConection = tk.Label(viktor, text="Estado: Desconectado", fg="red", font=("Arial", 10))
lbConection.pack(pady=5)

lbTitleTemp = tk.Label(viktor, text="Temperatura Actual", font=("Arial", 12))
lbTitleTemp.pack(pady=10)

lbTemp = tk.Label(viktor, text="--", font=("Arial", 24))
lbTemp.pack()

lbTempf = tk.Label(viktor, text="--", font=("Arial", 24))
lbTempf.pack()

lbVaul = tk.Label(viktor, text="--", font=("Arial", 24))
lbVaul.pack()

btnConectar = tk.Button(viktor, text="Conectar Arduino",bg= "green", fg = "white", command=conectar)
btnConectar.pack(pady=5)

btnDesconectar = tk.Button(viktor, text="Desconectar Arduino",bg = "red", fg = "white", command=desconectar)
btnDesconectar.pack(pady=5)

btnGuardar = tk.Button(viktor, text="Guardar Usuario", command=guardar_valores)
btnGuardar.pack(pady=5)

btnBorrar = tk.Button(viktor, text="Borrar Campos", command=limpiar_campo)
btnBorrar.pack(pady=5)


viktor.mainloop()
