#####ejercicio 1#####

from datetime import datetime, timedelta, timezone
from servicios import CorteCabello, Coloracion
from cita import Cita, EstadoInvalidoError, SolapamientoError
from agenda import Agenda

def demo():
    agenda = Agenda()
    ahora = datetime.now(timezone.utc) + timedelta(days=1)
    c1 = Cita(cliente="Ana", profesional="Pedro", inicio=ahora)
    c1.asignar_servicio(CorteCabello())
    agenda.agregar(c1)
    # otra cita para el mismo profesional que colisiona -> debe fallar al agregar si duración ya está fijada
    c2 = Cita(cliente="Luis", profesional="Pedro", inicio=ahora + timedelta(minutes=15))
    c2.asignar_servicio(CorteCabello())
    try:
        agenda.agregar(c2)
    except ValueError as e:
        print("Detectado al agregar (esperado):", e)
    # cita en otro horario correcto
    c3 = Cita(cliente="María", profesional="Pedro", inicio=ahora + timedelta(minutes=40))
    c3.asignar_servicio(Coloracion())
    # agregarla (no solapa porque coloracion dura 90)
    try:
        agenda.agregar(c3)
    except Exception as e:
        print("Error inesperado:", e)
    # confirmar c1
    try:
        c1.confirmar("cliente confirmó", agenda)
        print("c1 confirmada")
    except Exception as e:
        print("Error al confirmar c1:", e)
    # cancelar c3
    c3.cancelar("cliente canceló")
    print("c3 estado:", c3.estado)
    # mostrar historial c1
    for ev in c1.historial_eventos:
        print(ev)
if __name__ == "__main__":
    demo()


###### ejercicio 2#####
from datetime import date, time, timedelta
from models import Colaborador, Franja
from politicas import TurnoFlexible
from evento import now_evento

def demo():
    # colaboradores
    c1 = Colaborador("c1","Ana", 20, "manana", [])
    c2 = Colaborador("c2","Beto", 20, "tarde", [])
    # franjas: lunes a viernes, 08:00-12:00 (mañana)
    semana = date.today()
    franjas = []
    for i in range(5):
        dia = semana + timedelta(days=i)
        franjas.append(Franja(dia, time(8,0), time(12,0)))
    politica = TurnoFlexible()
    asignados = politica.asignar(semana, [c1,c2], franjas)
    for ta in asignados:
        if ta is None:
            print("Franja sin asignar")
        else:
            print(f"Franja {ta.franja.dia}: {ta.responsable.nombre} forzada={ta.marcado_forzado}")
if __name__ == "__main__":
    demo()


######## ejercicio 3 #####


from datetime import datetime, timedelta, timezone
from models import Cancha, Reserva, AgendaReservas
from tarifas import TarifaBase
from politicas_cancelacion import CancelacionFlexible

def demo():
    cancha = Cancha("c1","Cancha Central")
    agenda = AgendaReservas()
    inicio = datetime.now(timezone.utc) + timedelta(days=2, hours=10)
    fin = inicio + timedelta(hours=2)
    # bloquear mantencion
    # cancha.bloquear_mantencion(inicio+timedelta(days=1), fin+timedelta(days=1))
    reserva = Reserva(cancha, "Club X", inicio, fin)
    tarifa = TarifaBase(1000, 1200, 1500)
    reserva.cotizar(tarifa)
    print("Importe cotizado:", reserva.importe)
    # agregar a agenda (validando solapes)
    agenda.agregar(reserva)
    # confirmar
    reserva.confirmar("cliente confirmó", agenda)
    print("Estado reserva:", reserva.estado)
    # cancelar con política flexible 48h antes -> sin penalizacion
    pol = CancelacionFlexible()
    penal = reserva.cancelar("cliente se arrepintió", pol, horas_previas=48)
    print("Penalizacion:", penal)
if __name__ == "__main__":
    demo()
  
######## ejercicio 4 ######

from models import Suscriptor, Retiro, EstrategiaPeso, SYSTEM_STRATEGY
from materiales import Plastico, Vidrio, PapelCarton
from datetime import datetime, timezone, timedelta

def demo():
    sus = Suscriptor("s1","Calle Falsa 123")
    mat = Plastico()
    retiro1 = Retiro(sus, mat, 3.5, datetime.now(timezone.utc))
    retiro1.validar()
    print("Saldo puntos tras retiro1:", sus.saldo_puntos)
    # retiro que excede max kg => particionar
    retiro2 = Retiro(sus, mat, 20.0, datetime.now(timezone.utc))
    retiro2.validar()
    print("Saldo puntos tras retiro2:", sus.saldo_puntos)
    # mostrar eventos
    for ev in retiro2.historial_eventos:
        print(ev)
if __name__ == "__main__":
    demo()


###### ejercicio 5 ######

