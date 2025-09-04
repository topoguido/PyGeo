import string
from datetime import datetime
from geopy.distance import geodesic
from geographiclib.geodesic import Geodesic

def generar_kml_backend(puntos, nombre_base="terreno"):
    """
    Genera un archivo KML compatible con Google Earth.

    Parámetros:
    - puntos: lista de tuplas (lat, lon)
    - nombre_base: nombre base para el archivo KML

    Retorna:
    - nombre_archivo: nombre del KML generado
    - area_m2: área aproximada del polígono en m²
    """

    # Generar nombre de archivo único con fecha/hora
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"{nombre_base}_{timestamp}.kml"

    # Cabecera KML con estilos
    kml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<kml xmlns="http://www.opengis.net/kml/2.2">',
           '  <Document>',
           f'    <name>{nombre_archivo}</name>',
           '    <Style id="polyStyle">',
           '      <LineStyle>',
           '        <color>ff0000ff</color>',  # Borde azul
           '        <width>2</width>',
           '      </LineStyle>',
           '      <PolyStyle>',
           '        <color>7fffffff</color>',  # Relleno semitransparente
           '      </PolyStyle>',
           '    </Style>',
           '    <Style id="lineStyle">',
           '      <LineStyle>',
           '        <color>ff00ff00</color>',  # Línea verde
           '        <width>2</width>',
           '      </LineStyle>',
           '    </Style>']

    # Letras para identificar puntos (A-Z, AA, AB, etc.)
    letras = []
    base = string.ascii_uppercase
    for l in base:
        letras.append(l)
    if len(puntos) > 26:
        for l1 in base:
            for l2 in base:
                letras.append(l1 + l2)
                if len(letras) >= len(puntos):
                    break
            if len(letras) >= len(puntos):
                break

    # Agregar Placemark para cada punto
    for i, (lat, lon) in enumerate(puntos):
        letra = letras[i]
        kml.append('    <Placemark>')
        kml.append(f'      <name>{letra}</name>')
        kml.append(f'      <description>Latitud: {lat}, Longitud: {lon}</description>')
        kml.append('      <Point>')
        kml.append(f'        <coordinates>{lon},{lat},0</coordinates>')
        kml.append('      </Point>')
        kml.append('    </Placemark>')

    # Calcular área geodésica del polígono
    geod = Geodesic.WGS84
    polygon = geod.Polygon()
    for lat, lon in puntos:
        polygon.AddPoint(lat, lon)
    # Cerrar el polígono
    lat0, lon0 = puntos[0]
    polygon.AddPoint(lat0, lon0)

    # Ajuste seguro para cualquier versión de geographiclib
    resultado = polygon.Compute()
    if isinstance(resultado, tuple):
        _, info = resultado
    else:
        info = resultado

    area_m2 = abs(info['area'])

    # Polígono que une todos los puntos
    kml.append('    <Placemark>')
    kml.append('      <name>Polígono del terreno</name>')
    kml.append(f'      <description>Área aproximada: {area_m2:.2f} m²</description>')
    kml.append('      <styleUrl>#polyStyle</styleUrl>')
    kml.append('      <Polygon>')
    kml.append('        <extrude>0</extrude>')
    kml.append('        <tessellate>1</tessellate>')
    kml.append('        <altitudeMode>clampToGround</altitudeMode>')
    kml.append('        <outerBoundaryIs>')
    kml.append('          <LinearRing>')
    kml.append('            <coordinates>')
    for lat, lon in puntos:
        kml.append(f'              {lon},{lat},0')
    kml.append(f'              {lon0},{lat0},0')  # cerrar polígono
    kml.append('            </coordinates>')
    kml.append('          </LinearRing>')
    kml.append('        </outerBoundaryIs>')
    kml.append('      </Polygon>')
    kml.append('    </Placemark>')

    # Agregar un Placemark por cada segmento de línea entre puntos consecutivos con distancia
    for i in range(len(puntos) - 1):
        lat1, lon1 = puntos[i]
        lat2, lon2 = puntos[i + 1]
        letra1 = letras[i]
        letra2 = letras[i + 1]
        distancia = geodesic((lat1, lon1), (lat2, lon2)).meters
        kml.append('    <Placemark>')
        kml.append(f'      <name>Línea {letra1}-{letra2}</name>')
        kml.append(f'      <description>Segmento entre {letra1} y {letra2}, distancia: {distancia:.2f} m</description>')
        kml.append('      <styleUrl>#lineStyle</styleUrl>')
        kml.append('      <LineString>')
        kml.append('        <tessellate>1</tessellate>')
        kml.append('        <coordinates>')
        kml.append(f'          {lon1},{lat1},0')
        kml.append(f'          {lon2},{lat2},0')
        kml.append('        </coordinates>')
        kml.append('      </LineString>')
        kml.append('    </Placemark>')

    # Cierre del KML
    kml.append('  </Document>')
    kml.append('</kml>')

    # Guardar archivo
    with open(nombre_archivo, 'w', encoding='utf-8') as f:
        f.write('\n'.join(kml))

    # Retornar información
    return nombre_archivo, area_m2


# ===============================
# Ejemplo de uso como backend
# ===============================
if __name__ == "__main__":
    # Esto se puede reemplazar desde la GUI
    puntos_gps = [
        (-32.262600, -65.031090),
        (-32.261060, -65.030810),
        (-32.261130, -65.030700),
        (-32.262630, -65.030960),
    ]
    archivo, area = generar_kml_backend(puntos_gps)
    print(f"KML generado: {archivo} con área aproximada {area:.2f} m²")
