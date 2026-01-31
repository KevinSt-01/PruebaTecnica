from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render,redirect
from .models import Contenedor
from django.contrib import messages
from fpdf import FPDF

# Create your views here.
def view_dash(request): 
    contenedores = Contenedor.objects.all()
    return render(request,'Dash.html', {"contenedores": contenedores})

def registrar_contenedor(request): 
    if request.method == 'POST': 
        codigo = request.POST.get("codigo")
        descripcion = request.POST.get("descripcion")
        fecha_creacion = request.POST.get("fecha_creacion")
        estado = request.POST.get("estado")
        
        if Contenedor.objects.filter(codigo=codigo).exists():
            messages.error(request, f"YA EXISTE EL CONTENEDOR {codigo} ")
            return redirect("dash")
    
        contenedor = Contenedor(codigo = codigo, descripcion = descripcion, fecha_creacion = fecha_creacion, estado = estado)
        contenedor.save()
    
        messages.success(request, f"Contenedor {codigo} registrado.!")
        return redirect("dash")
    
    return render(request,"Dash.html")



PASOS = {
    1: {
        "descripcion": "Reserva del contenedor",
        "subprocesos": [""]
    },
    2: {
        "descripcion": "Contenedor cargado",
        "subprocesos": [
            "Adjuntar factura (PDF)",
            "Adjuntar packing list (TXT)",
            "Confirmar INVIMA correcto y adjuntarlo (PDF)",
            "Confirmar SKU’s correctos (CHECK)"
        ]
    },
    3: {
        "descripcion": "Contenedor en puerto origen",
        "subprocesos": [""]
    },
    4: {
        "descripcion": "Zarpado",
        "subprocesos": [
            "Confirmar factura verificada y enviada a OPEN (CHECK)",
            "Confirmar envío a agencia de aduanas (factura + packing) (CHECK)",
            "Registro VUCE iniciado (CHECK)"
        ]
    },
    5: {"descripcion": "En tránsito", "subprocesos": []},
    6: {"descripcion": "Arribo en destino", "subprocesos": []},
    7: {
        "descripcion": "Finalización y entrega DTA",
        "subprocesos": [
            "Solicitar turno en puerto (CHECK)",
            "Garantizar un camión (CHECK)"
        ]
    },
    8: {
        "descripcion": "En zona franca",
        "subprocesos": ["Avisar a la DIAN la llegada (CHECK)"]
    },
    9: {
        "descripcion": "Nacionalización",
        "subprocesos": [
            "Recibos de pago generados (CHECK)",
            "Impuestos pagados (adjuntar documentos PDF)",
            "Selectividad (CHECK)"
        ]
    },
    10: {"descripcion": "Solicitud de recogida", "subprocesos": []},
    11: {
        "descripcion": "Entrega en bodega",
        "subprocesos": [
            "Verificación de cantidades",
            "Liquidación de costos",
            "Cálculo de precios",
            "Divisas informadas al banco",
            "Ingreso del contenedor al sistema contable"
        ]
    },
}
    
def detalle_contenedor(request): 
    contenedor = None
    proceso = None
    if request.method == "POST": 
        codigo = request.POST.get("codigo")
        try: 
            contenedor = Contenedor.objects.get(codigo = codigo)
            proceso = PASOS.get(contenedor.paso_actual)
        except Contenedor.DoesNotExist: 
            messages.error(request,f"EL CONTENEDOR CON CÓDIGO {codigo} NO EXISTE ✖️.")
            contenedor = None   
            proceso = None
    contenedores = Contenedor.objects.all()
    return render(request, "Dash.html", {"contenedores": contenedores ,"contenedor": contenedor, "proceso": proceso})


def actualizar_contenedor(request): 
    if request.method == "POST": 
        codigo = request.POST.get("codigo")

        contenedor = get_object_or_404(Contenedor, codigo=codigo)


        if contenedor.paso_actual == 11:
            messages.warning(
                request,
                f"EL CONTENEDOR {codigo} YA ESTÁ FINALIZADO ❌"
            )
            return redirect("dash")
            """return render(
                request,
                "Dash.html",
                {"codigo": contenedor.codigo, "proceso": PASOS.get(contenedor.paso_actual)}
            )"""
        contenedor.descripcion = request.POST.get("descripcion")
        contenedor.estado = request.POST.get("estado")
        contenedor.actualizado = request.POST.get("fecha_de_carga")

        contenedor.paso_actual += 1

        if contenedor.paso_actual == 11:
            messages.success(
                request,
                f"CONTENEDOR {codigo} FINALIZADO CORRECTAMENTE 🔚"
            )
        else:
            messages.success(
                request,
                f"CONTENEDOR {codigo} ACTUALIZADO CORRECTAMENTE ✔️"
            )

        contenedor.save()
        return redirect("dash")

        """return render(
            request,
            "Dash.html",
            {"codigo": contenedor.codigo, "proceso": PASOS.get(contenedor.paso_actual)}
        )"""


def eliminar_contenedor(request): 
    if request.method  == "POST": 
        codigo = request.POST.get("codigo")
        try:
        
            contenedor = Contenedor.objects.get(codigo = codigo)
            contenedor.delete()
            messages.success(request,f"EL CONTENEDOR {codigo} FUE ELIMINADO CORRECTAMENTE 🚩.")
        except Contenedor.DoesNotExist:
            messages.error(request, f"NO EXISTE UN CONTENEDDOR CON EL CÓDIGO {codigo} ✖️.")
        
        return redirect("dash")
    
    

def clean(text):
    return str(text).replace("’", "'").replace("“", '"').replace("”", '"')

def pdf_contenedor(request):
    codigo = request.POST.get('codigo')


    try: 
        contenedor = Contenedor.objects.get(codigo=codigo)
    except Contenedor.DoesNotExist: 
        messages.error(request, f"NO EXISTE NINGÚN CONTENEDOR CON EL CÓDIGO {codigo}")
        return render(request,"Dash.html")

    proceso = PASOS.get(contenedor.paso_actual)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename={codigo}.pdf'

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', size=12)

    pdf.set_font('Arial','B',16)
    pdf.cell(0,12,'REPORTE DEL CONTENEDOR', border=1,ln=True, align='C')
    pdf.ln(6)

    pdf.set_font("Arial", "B", size = 11)
    
    pdf.cell(0, 10, f'Código: {contenedor.codigo}', border=1, ln=True)
    pdf.cell(0, 10, f'Descripción: {clean(contenedor.descripcion)}',border=1, ln=True)
    pdf.cell(0, 10, f'Paso actual: {contenedor.paso_actual}', border=1, ln=True)
    pdf.cell(0, 10, f'Fecha de reserva: {contenedor.fecha_creacion}', border=1, ln=True)
    pdf.cell(0, 10, f'Estado: {contenedor.estado}',border=1, ln=True)
    
    pdf.ln(4)
    
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0,8,'Proceso', border=1,ln=True)
    pdf.set_font('Arial', size=11)
    
    
    if proceso: 
        pdf.multi_cell(0,8,f"{proceso['descripcion']}", border=1)
        subprocesos = proceso.get("subprocesos")
        
        if subprocesos: 
            pdf.ln(2)
            pdf.cell(0,8,"Subprocesos", ln=True)
            for sub in subprocesos: 
                pdf.multi_cell(0,8,f" - {clean(sub)}", border=1)
        else: 
            pdf.multi_cell(0,8,"Sin subprocesos", border=1)
    else: 
        pdf.multi_cell(0,8,"No hay proceso definido", border=1)
    
    pdf.ln(4)

    pdf.cell(0, 10, f'Fecha de carga: {contenedor.actualizado if contenedor.actualizado else "Sin fecha"}',border=1, ln=True)
    
    

    response.write(pdf.output(dest='S').encode('latin-1'))
    return response
        

def pdf_general(request):
    contenedores = Contenedor.objects.all()

    if not contenedores.exists():
        messages.error(request, "No hay contenedores registrados")
        return redirect("dash")

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename=contenedores.pdf'

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 12, 'REPORTE GENERAL DE CONTENEDORES', border=1, ln=True, align='C')
    pdf.ln(5)

    for contenedor in contenedores: 
        pdf.ln(5)
        proceso = PASOS.get(contenedor.paso_actual)

        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 8, f"Código: {contenedor.codigo}", border=1, ln=True)

        pdf.set_font('Arial', size=10)
        pdf.cell(0, 8, f"Descripción: {clean(contenedor.descripcion)}", border=1, ln=True)
        pdf.cell(0, 8, f"Paso actual: {contenedor.paso_actual}", border=1, ln=True)
        pdf.cell(0, 8, f"Estado: {contenedor.estado}", border=1, ln=True)
        pdf.cell(0, 8, f"Fecha reserva: {contenedor.fecha_creacion}", border=1, ln=True)
        pdf.cell(
            0, 8,
            f"Fecha de carga: {contenedor.actualizado if contenedor.actualizado else 'Sin fecha'}",
            border=1, ln=True
        )

        pdf.ln(2)
        pdf.set_font('Arial', 'B', 10)
        pdf.cell(0, 8, "Proceso", border=1, ln=True)

        pdf.set_font('Arial', size=10)
        if proceso:
            pdf.multi_cell(0, 8, clean(proceso['descripcion']), border=1)

            subprocesos = proceso.get("subprocesos")
            if subprocesos:
                for sub in subprocesos:
                    pdf.multi_cell(0, 8, f"- {clean(sub)}", border=1)
            else:
                pdf.multi_cell(0, 8, "Sin subprocesos", border=1)
        else:
            pdf.multi_cell(0, 8, "No hay proceso definido", border=1)

        pdf.ln(4)  # separación entre contenedores

    response.write(pdf.output(dest='S').encode('latin-1'))
    return response
