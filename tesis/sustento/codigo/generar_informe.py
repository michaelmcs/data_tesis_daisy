"""Genera el informe de sustento, matrices y registro de cambios del proyecto de tesis (Word).
Formato: texto negro, tablas en gris, ecuaciones como objetos de ecuación de Word (OMML).
Uso: python generar_informe.py
"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import parse_xml
from docx.enum.section import WD_ORIENT

BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "figuras"
OUT = BASE / "Informe_sustento_y_cambios.docx"
NEGRO = RGBColor(0, 0, 0)

doc = Document()
for s in doc.sections:
    s.top_margin = s.bottom_margin = Cm(2); s.left_margin = Cm(2.5); s.right_margin = Cm(2)
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11); st.font.color.rgb = NEGRO
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
for n in ("Heading 1", "Heading 2", "Heading 3", "Title"):
    h = doc.styles[n]; h.font.name = "Times New Roman"; h.font.color.rgb = NEGRO; h.font.bold = True
    rf = h.element.rPr.rFonts
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    rf.set(qn("w:eastAsia"), "Times New Roman")
    pPr = h.element.get_or_add_pPr()
    for b in pPr.findall(qn("w:pBdr")): pPr.remove(b)
doc.styles["Heading 1"].font.size = Pt(13); doc.styles["Heading 2"].font.size = Pt(11.5); doc.styles["Title"].font.size = Pt(15)


def P(t, it=False, al=None):
    p = doc.add_paragraph(); r = p.add_run(t); r.italic = it
    p.paragraph_format.alignment = al if al is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def H(t, n=1): doc.add_heading(t, n)


def T(enc, filas, anchos=None, fs=8.5):
    t = doc.add_table(rows=1, cols=len(enc)); t.style = "Table Grid"
    for i, e in enumerate(enc):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(e); r.bold = True; r.font.size = Pt(fs)
        c._tc.get_or_add_tcPr().append(parse_xml('<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="clear" w:color="auto" w:fill="D9D9D9"/>'))
    for f in filas:
        cs = t.add_row().cells
        for i, v in enumerate(f):
            cs[i].text = ""; r = cs[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(fs)
            cs[i].paragraphs[0].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    borders = parse_xml('<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">' + "".join(
        f'<w:{b} w:val="single" w:sz="4" w:color="808080"/>' for b in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>")
    t._tbl.tblPr.append(borders)
    if anchos:
        t.autofit = False
        for row in t.rows:
            for i, w in enumerate(anchos): row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


# ---- ecuaciones OMML
M = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def R(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{esc(t)}</m:t></m:r>'
def SUB(e, s): return f"<m:sSub><m:e>{e}</m:e><m:sub>{s}</m:sub></m:sSub>"
def SUP(e, s): return f"<m:sSup><m:e>{e}</m:e><m:sup>{s}</m:sup></m:sSup>"
def FR(n, d): return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
def SUM(sub, e, sup=""):
    h = "" if sup else '<m:supHide m:val="1"/>'
    return f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/>{h}</m:naryPr><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup><m:e>{e}</m:e></m:nary>'
def PAR(e, b="(", c=")"): return f'<m:d><m:dPr><m:begChr m:val="{b}"/><m:endChr m:val="{c}"/></m:dPr><m:e>{e}</m:e></m:d>'
def EQ(x):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p._p.append(parse_xml(f'<m:oMathPara {M}><m:oMath>{x}</m:oMath></m:oMathPara>'))


def FIGURA(n, archivo, titulo, nota, ancho=15.5):
    p = doc.add_paragraph(); r = p.add_run(f"Figura {n}"); r.bold = True
    p2 = doc.add_paragraph(); r = p2.add_run(titulo); r.italic = True
    doc.add_picture(str(FIG / archivo), width=Cm(ancho)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = doc.add_paragraph(); r = q.add_run("Nota. "); r.italic = True; q.add_run(nota)


C = SUB(R("C"), R("i,t+1"))
# =====================================================================
doc.add_heading("Informe de sustento, matrices y registro de cambios", 0)
P("Proyecto de tesis: Adaptación eficiente de parámetros con DoRA para la predicción del riesgo académico a partir de variables de vulnerabilidad socioeconómica en estudiantes de la Universidad Nacional del Altiplano de Puno. Maestría en Informática, Escuela de Posgrado, UNA Puno.")
P("Este documento acompaña al Word del proyecto. Reúne el sustento que no cabe en el límite de extensión del proyecto: la evaluación crítica del encargo de revisión, la matriz normativa verificada, las definiciones formales, el protocolo estadístico, las matrices de antecedentes, operacionalización y trazabilidad, las figuras y el registro de cambios con su justificación. Fecha de elaboración: 22 de diciembre de 2026.")

H("1. Evaluación crítica del encargo de revisión")
P("Cada pedido del encargo se contrastó con el proyecto real antes de aplicarlo. La tabla indica qué se hizo, por qué y para qué. Los pedidos que no se aplicaron tal cual se explican, porque aplicarlos habría introducido incoherencias que el jurado podría observar.")
T(["Pedido", "Decisión", "Por qué", "Para qué"], [
 ["Fundamentar el umbral de 11 con la normativa UNA", "Aplicado con citas verificadas en los PDF oficiales", "El jurado pidió citar el artículo que respalda el umbral", "Que la variable dependiente tenga base normativa explícita"],
 ["Distinguir riesgo temprano, rendimiento deficiente y riesgo institucional", "Aplicado en 6.2 y en este informe", "El riesgo institucional (3.ª y 4.ª matrícula) llega tarde para prevenir", "Justificar la perspectiva preventiva sin contradecir la norma"],
 ["Criterio principal: desaprobar al menos un curso; secundario: PPS < 11", "Aplicado; se analizan por separado", "PPS < 11 implica al menos un curso desaprobado: combinarlos con O sería redundante", "Evitar un desenlace compuesto mal definido"],
 ["Retirar el 70 % de créditos", "Aplicado", "No se encontró en las normas consultadas", "Que todo umbral tenga respaldo"],
 ["Predicción desde la admisión", "No aplicado tal cual; corte en el registro de la ficha", "La muestra son estudiantes de todos los semestres con ficha de la convocatoria anual, no ingresantes", "Que el momento de predicción coincida con los datos reales"],
 ["Validación temporal por cohortes", "Condicional: se añade solo si la universidad entrega fichas de más de una convocatoria; la principal es la validación anidada", "Los datos aún se solicitarán y no se sabe cuántas convocatorias habrá", "Declararla solo si los datos la permiten"],
 ["Fundamentación de LLM y serialización de datos", "No aplicado", "El proyecto usa TabPFN, modelo preentrenado para tablas, no un LLM", "No cambiar el alcance aprobado ni el modelo comparador real"],
 ["Margen de no inferioridad de 0.05 en AUPRC", "Aplicado como decisión metodológica, con sensibilidad 0.01 y 0.03", "La literatura no fija un margen para modelos educativos", "No presentar el margen como estándar"],
 ["IC bilateral 95 % con bootstrap pareado", "IC bilateral 95 % con t corregida; bootstrap como sensibilidad, aceptado por el autor", "La t corregida incluye la variación por reentrenamiento entre particiones", "Un solo procedimiento principal coherente con la validación anidada"],
 ["15 figuras dentro del proyecto", "Generadas en la carpeta de sustento", "El proyecto tiene un límite de 20 hojas en total, con bibliografía y anexo", "Respetar el formato EPG y conservar las figuras para la sustentación"],
 ["Experimento con trayectoria previa", "No incorporado", "Reintroduce la confusión que observó el jurado entre predictores y desenlace", "Mantener el foco del título; queda como trabajo futuro"],
], [3.2, 3.4, 4.6, 4.2])

H("2. Fundamentación normativa")
P("Las disposiciones se verificaron directamente en los documentos oficiales descargados de los portales de transparencia de la UNA Puno y de gob.pe el 22 de diciembre de 2026. Las páginas se indican como página del PDF y, cuando difiere, página impresa.")
T(["Norma", "Aprobación", "Artículo y página", "Disposición", "Interpretación y aplicación", "Vigencia"], [
 ["Ley N.° 30220, Ley Universitaria (2014)", "Publicada el 9 de julio de 2014; edición oficial MINJUSDH 2023", "Art. 102, PDF p. 69", "Tres desaprobaciones de una misma materia: separación temporal por un año; cuarta: retiro definitivo. El estatuto puede prever separación definitiva a la tercera", "Define consecuencias de la desaprobación reiterada; sustenta el riesgo institucional, no el umbral de 11", "Vigente; sin modificación del art. 102 en la edición oficial"],
 ["Estatuto UNA 2023", "Res. de Asamblea Universitaria 008-2023-AU-UNA y 021-2023-AU-UNA", "Art. 40, p. 32", "La nota mínima aprobatoria es once (11)", "Respaldo directo del umbral del desenlace principal", "Vigente"],
 ["Estatuto UNA 2023", "Ídem", "Art. 255.4, p. 106", "Escala vigesimal; aprobatoria de 11 a 20 y desaprobatoria de 0 a 10", "Define curso desaprobado", "Vigente"],
 ["Estatuto UNA 2023", "Ídem", "Art. 264, p. 113", "Matrícula condicionada; tutoría obligatoria a la segunda desaprobación; otro docente a la tercera", "Riesgo institucional y punto de intervención tutorial", "Vigente"],
 ["Reglamento de Evaluación del Aprendizaje 2021", "RR 2359-2021-R-UNA, 30-11-2021", "Arts. 27 y 28, PDF p. 10, impresa 7", "Escala de 0 a 20; 17 a 20 excelente, 14 a 16 bueno, 11 a 13 regular, 0 a 10 deficiente", "Escala cualitativa de la Figura 2", "Vigente según el portal; confirmar si hubo una versión posterior"],
 ["Reglamento de Evaluación 2021", "Ídem", "Art. 29, PDF p. 10, impresa 7", "Inasistencia del 100 % en una unidad: calificativo 00", "La inasistencia total cuenta como desaprobación", "Ídem"],
 ["Reglamento de Evaluación 2021", "Ídem", "Art. 31, PDF p. 10, impresa 7", "Fracción de 0.5 o más se redondea al entero superior", "La nota final que se usa es la redondeada", "Ídem"],
 ["Reglamento de Evaluación 2021", "Ídem", "Art. 36, PDF p. 11, impresa 8", "Aprueba con promedio final de 11 o más; con 10 o menos, desaprobado", "Definición operacional del curso desaprobado", "Ídem"],
 ["Reglamento de Evaluación 2021", "Ídem", "Art. 37, PDF p. 11, impresa 8", "Prácticas, laboratorios y similares se evalúan con su reglamento específico", "Esos cursos conservan su nota final", "Ídem"],
 ["Reglamento de Matrícula 2025", "RR 0974-2025-R-UNA, 28-03-2025", "Arts. 44 a 47, PDF p. 16", "Observado: desaprueba por primera y segunda vez; condicionada o riesgo académico: tercera y cuarta matrícula; tutor desde la segunda desaprobación; separación a la tercera, retiro a la cuarta", "Riesgo institucional que usan Escobar-Mamani y Cuentas (2024)", "Vigente desde 2025; los periodos previos se rigen por la norma anterior"],
 ["Reglamento de Matrícula 2025, glosario", "Ídem", "Numerales 6 y 14 a 17, PDF pp. 31 y 32", "Condición académica: regular, observado y riesgo académico", "Ver inconsistencias abajo", "Ídem"],
 ["DS N.° 016-2024-JUS, Reglamento de la Ley 29733", "Publicado el 30-11-2024", "Art. 41, PDF p. 11; 1.ª DCF, PDF p. 24", "Disociación de datos; vigencia a los 120 días de su publicación", "Sustenta la seudonimización y la presentación agregada", "Vigente"],
], [2.6, 2.6, 2.2, 3.6, 3.2, 2.0], fs=8)
P("Inconsistencias internas del Reglamento de Matrícula 2025. El numeral 14 del glosario incluye en la condición regular a quien desaprueba por primera vez, mientras que el artículo 44 llama observado a quien desaprueba por primera y segunda vez. El numeral 17 llama separado a quien desaprueba por cuarta vez, mientras que el artículo 47 habla de retiro definitivo. Estas diferencias no afectan al proyecto, porque su desenlace principal se define por la nota del curso y no por la condición administrativa, pero conviene mencionarlas si el jurado pregunta.")
P("Búsqueda de criterios alternativos. En las normas consultadas no se identificó una definición de riesgo académico basada en un promedio ponderado semestral menor de 11 ni en la aprobación de menos del 70 % de los créditos. Por ello el PPS < 11 se presenta como desenlace secundario propuesto por la investigación y el 70 % se retiró.")

H("3. Definición conceptual y operacional del riesgo académico")
P("Riesgo académico institucional: condición administrativa que la norma asigna por desaprobaciones o matrículas reiteradas (UNA, 2025, arts. 44 y 45). Riesgo académico temprano: definición preventiva de esta investigación, la desaprobación de al menos un curso en el periodo siguiente al registro de la ficha. Rendimiento global deficiente: promedio ponderado semestral menor de 11. No son equivalentes: el primero llega después de varias desaprobaciones, mientras que los dos últimos se observan en un solo periodo y permiten intervenir antes.")
P("Sea C el conjunto de cursos del estudiante i con nota final válida en el periodo t+1, n la nota final redondeada según el artículo 31, k los créditos, con k > 0, e I la función indicadora:")
EQ(SUB(R("Y"), R("i,t+1")) + R("=") + R("I", True) + PAR(SUM(R("c∈") + C, R("I", True) + PAR(SUB(R("n"), R("ic")) + R("<11"))) + R("≥1")))
EQ(SUB(R("PPS"), R("i,t+1")) + R("=") + FR(SUM(R("c∈") + C, SUB(R("k"), R("c")) + SUB(R("n"), R("ic"))), SUM(R("c∈") + C, SUB(R("k"), R("c")))))
P("Demostración de que el desenlace secundario implica el principal. Si todas las notas cumplen n ≥ 11 y todos los créditos son positivos, entonces la suma de k por n es mayor o igual que 11 por la suma de k, de modo que PPS ≥ 11. Por contraposición, PPS < 11 implica que existe al menos un curso con n < 11, es decir, Y = 1. La implicación exige que ambos desenlaces usen el mismo conjunto de cursos y la misma nota redondeada. La fórmula oficial del promedio ponderado de la UNA debe confirmarse con la Oficina de Tecnología de la Información, porque los reglamentos consultados no la publican.")

H("4. Momento de predicción y situaciones especiales")
P("El corte es el registro de la ficha socioeconómica. Los predictores son solo datos de la ficha y el desenlace se mide en el periodo siguiente (Figura 6). Esto evita la fuga de información descrita por Kapoor y Narayanan (2023), en la que datos posteriores a la predicción contaminan el entrenamiento.")
T(["Situación", "Tratamiento", "Fundamento"], [
 ["No se matricula en t+1 o abandona", "Se excluye del análisis principal; se describe aparte y se prueba como riesgo en sensibilidad", "No hay resultado observable; no se asume sin riesgo"],
 ["Retiro formal de curso", "No cuenta como desaprobación", "No hay nota final"],
 ["Inasistencia total", "Cuenta como desaprobación", "Calificativo 00 (UNA, 2021, art. 29)"],
 ["Matrícula anulada o reserva", "Excluido del análisis principal", "Sin resultado observable"],
 ["Calificaciones incompletas", "Se solicitará el acta final; si falta, se excluye el curso", "Evitar etiquetas imputadas"],
 ["Cursos con reglamento específico", "Se usa su nota final", "UNA (2021, art. 37)"],
 ["Traslados y convalidaciones", "Solo cursos cursados en t+1; las convalidaciones no cuentan", "Una convalidación no es un resultado del periodo"],
 ["Registros duplicados", "Se depuran por código seudonimizado y periodo", "Auditoría de calidad"],
 ["Diferente carga académica", "Se describe y se evalúa en el análisis de sensibilidad", "Más cursos elevan la probabilidad de desaprobar alguno"],
], [4.0, 6.5, 5.0])

H("5. Tabla 3 ampliada: operacionalización de la vulnerabilidad socioeconómica")
P("Solo incluye variables que ya figuran en la Tabla 3 del proyecto. La trayectoria académica se retiró de los predictores, porque se usa para construir el desenlace. Todas las variables están disponibles al momento del corte, porque provienen de la ficha.")
T(["Dimensión", "Indicadores", "Tipo y escala", "Fuente", "Tratamiento computacional", "Función"], [
 ["Económica", "Egresos en alimentación, educación, servicios y vestimenta; ingreso del estudiante trabajador; dependencia económica; temporalidad de la ocupación", "Cuantitativa de razón y categórica nominal", "Ficha socioeconómica", "Texto a número; imputación con mediana e indicador", "Predictor"],
 ["Vivienda", "Condición, material y extensión de la vivienda; estructura; servicios básicos; equipamiento", "Categórica nominal y ordinal; binaria", "Ficha", "Codificación binaria de campos multivalor", "Predictor"],
 ["Familiar", "Supervivencia, edad, instrucción, ocupación y condición laboral de los progenitores; sostén del hogar; hermanos; abandono; vivir solo", "Categórica, ordinal y discreta", "Ficha", "Diccionarios de categorías; ordinal para instrucción", "Predictor"],
 ["Salud y alimentación", "Tipo de seguro; enfermedad del estudiante y de familiares; lugar de alimentación", "Categórica nominal", "Ficha", "Normalización de texto libre; dato sensible", "Predictor"],
 ["Territorial e institucional", "Lugar de nacimiento; facultad; programa; edad", "Nominal y de razón", "Ficha", "Codificación; variables de equidad", "Predictor y estrato de equidad"],
 ["Derivadas", "Perfil de vulnerabilidad; gasto per cápita; proporción del gasto en alimentación; índices de servicios y equipamiento", "Nominal y de razón", "Calculadas", "Se calculan dentro de cada partición de entrenamiento", "Predictor"],
 ["Desenlace", "Curso desaprobado en t+1; PPS en t+1", "Binaria", "Historial académico", "Solo para la etiqueta", "Variable dependiente"],
], [2.4, 4.6, 2.4, 1.8, 3.2, 1.8], fs=8)

H("6. Fundamentación de LoRA y DoRA")
P("El modelo preentrenado del proyecto es TabPFN (Hollmann et al., 2025), un transformador entrenado con datos tabulares sintéticos que recibe la tabla directamente, sin convertir los registros en texto. Por eso no corresponde fundamentar ni serializar datos para un modelo de lenguaje. LoRA (Hu et al., 2022) congela la matriz preentrenada W₀, de dimensión d por k, y aprende una actualización de rango r con r mucho menor que d y k:")
EQ(SUP(R("W"), R("′")) + R("=") + SUB(R("W"), R("0")) + R("+") + R("BA") + R(",  B∈") + SUP(R("ℝ"), R("d×r")) + R(",  A∈") + SUP(R("ℝ"), R("r×k")))
P("DoRA (Liu et al., 2024) separa la magnitud y la dirección de los pesos y aplica LoRA solo a la dirección; m es un vector entrenable de magnitudes por columna:")
EQ(SUP(R("W"), R("′")) + R("=") + R("m") + FR(SUB(R("W"), R("0")) + R("+") + R("BA"), SUB(PAR(SUB(R("W"), R("0")) + R("+") + R("BA"), "‖", "‖"), R("c"))))
P("Parámetros entrenables por matriz: d·k en ajuste fino completo, r(d + k) en LoRA y r(d + k) + k en DoRA. La pérdida será la entropía cruzada binaria sobre la probabilidad estimada de riesgo. Los resultados originales de LoRA y DoRA provienen de modelos de lenguaje y visión; su desempeño en este dominio se evaluará empíricamente y no se extrapola (Figura 7).")

H("7. Métricas de evaluación")
P("La métrica primaria es la precisión promedio, AP, porque con clases desbalanceadas la curva de precisión y exhaustividad informa mejor que la ROC (Saito y Rehmsmeier, 2015). Se calcula con la definición escalonada de scikit-learn y no por integración trapezoidal, que interpola de forma optimista (Davis y Goadrich, 2006). Con VP, FP, VN y FN como verdaderos y falsos positivos y negativos:")
for x in [R("Precisión=") + FR(R("VP"), R("VP+FP")) + R(",   Sensibilidad=") + FR(R("VP"), R("VP+FN")) + R(",   Especificidad=") + FR(R("VN"), R("VN+FP")),
          SUB(R("F"), R("1")) + R("=") + FR(R("2·Precisión·Sensibilidad"), R("Precisión+Sensibilidad")) + R(",   TFN=") + FR(R("FN"), R("FN+VP")),
          R("AP=") + SUM(R("n"), PAR(SUB(R("R"), R("n")) + R("−") + SUB(R("R"), R("n−1"))) + SUB(R("P"), R("n"))) + R(",   Brier=") + FR(R("1"), R("N")) + SUM(R("i=1"), SUP(PAR(SUB(R("p"), R("i")) + R("−") + SUB(R("y"), R("i"))), R("2")), R("N"))]:
    EQ(x)
P("Relevancia institucional: la sensibilidad y la tasa de falsos negativos indican cuántos estudiantes que desaprobarán quedan sin alerta; la precisión indica cuántas alertas llegan a quien las necesita, lo que importa porque la oficina de bienestar tiene capacidad limitada; el Brier y la calibración importan porque la probabilidad ordena la priorización. El umbral y la calibración se ajustarán solo con datos de validación (Figura 11). Una diferencia de 0.05 en AP no equivale a detectar un 5 % menos de estudiantes.")

H("8. Protocolo estadístico de no inferioridad")
P("Para cada comparador c, que será el ajuste fino completo, LoRA y el mejor ensamble, se define D = AP(DoRA) − AP(c), con margen δ = 0.05 fijado antes de analizar los datos:")
EQ(SUB(R("H"), R("0")) + R(":  D≤−δ") + R(",\u2003\u2003") + SUB(R("H"), R("1")) + R(":  D>−δ"))
P("Estimación. D se estimará en cada una de las 15 particiones externas de la validación anidada. Su intervalo bilateral al 95 %, equivalente a un alfa unilateral de 0.025, se calculará con la t corregida para remuestreo (Nadeau y Bengio, 2003), que amplía la varianza para considerar el solapamiento entre conjuntos de entrenamiento. Por qué no el bootstrap como prueba principal: el bootstrap de predicciones fuera de partición remuestrea estudiantes, pero no refleja la variación por reentrenar los modelos, que con 1 796 casos es la mayor fuente de incertidumbre. Por eso queda como análisis de sensibilidad, con 10 000 remuestreos agrupados por estudiante. Multiplicidad: ajuste de Holm sobre las tres comparaciones.")
P("Regla de decisión (Figura 12): superioridad si el límite inferior supera 0; no inferioridad si supera −δ; inconcluso si el intervalo contiene −δ; inferioridad si el límite superior es menor que −δ. Un resultado no significativo nunca se interpretará como equivalencia (Walker y Nowacki, 2011). El margen es una decisión metodológica: la guía de la FDA (2016) se usa solo por sus principios generales, porque pertenece al ámbito clínico y no recomienda márgenes para modelos educativos. No se encontró literatura que fije un margen para la predicción del riesgo académico; por eso se informará la conclusión con 0.01 y 0.03 (Figura 13).")
P("Potencia. No se calcula ahora, porque depende de la varianza de D entre particiones, que no se conoce antes del experimento. Se estimará con la primera repetición de la validación y se informará como limitación si el intervalo resulta demasiado ancho para concluir. No se reportan cálculos inventados.")

H("9. Diseño experimental reproducible")
T(["Paso", "Qué se hará", "Por qué"], [
 ["1. Obtención autorizada", "Solicitud al Vicerrectorado Académico y dictamen de ética", "Ley 29733 y su reglamento"],
 ["2. Integración", "Enlace de ficha, historial y beneficios", "Panel estudiante por periodo"],
 ["3. Seudonimización", "Función resumen con sal reservada", "Disociación (MINJUSDH, 2024, art. 41)"],
 ["4. Auditoría de calidad", "Duplicados, rangos, faltantes", "Evitar etiquetas erróneas"],
 ["5. Limpieza", "Texto a número, diccionarios", "Variables utilizables"],
 ["6. Cohorte", "Ficha registrada y matrícula en t+1", "Resultado observable"],
 ["7. Desenlace", "Y y PPS según la sección 3", "Definición fija antes de modelar"],
 ["8. Predictores", "Solo datos de la ficha", "Sin fuga (Kapoor y Narayanan, 2023)"],
 ["9. Particiones", "Validación anidada 5 × 3 externas y 3 internas, estratificada; un estudiante aparece una vez", "Sin sesgo de selección (Cawley y Talbot, 2010)"],
 ["10. Referencias", "Regresión logística, Random Forest, XGBoost, LightGBM, CatBoost, TabPFN directo", "Práctica vigente en datos tabulares"],
 ["11. DoRA", "PEFT sobre capas lineales y de atención de TabPFN", "Objeto del estudio"],
 ["12. Hiperparámetros", "30 configuraciones por búsqueda bayesiana para cada condición", "Comparación justa"],
 ["13. Evaluación", "AP, F1, ROC, sensibilidad, especificidad", "Sección 7"],
 ["14. Calibración", "Brier y error de calibración esperado", "La probabilidad ordena la priorización"],
 ["15. Comparación global", "Friedman y contrastes posteriores, solo para ordenar", "Demšar (2006)"],
 ["16. No inferioridad", "Sección 8", "Hipótesis general"],
 ["17. Eficiencia", "Parámetros, tiempo, memoria GPU, inferencia (Figura 14)", "HE3"],
 ["18. Sensibilidad", "Márgenes, bootstrap, imputación múltiple, casos completos, carga académica", "Robustez"],
 ["19. Equidad", "Desempeño por facultad, procedencia y sexo si se registra", "Le Quy (2024)"],
 ["20. Reproducibilidad", "Git, semillas, entorno documentado", "Verificación independiente"],
], [3.2, 7.0, 5.3])

H("10. Matriz comparativa de antecedentes")
P("Datos tomados del texto del proyecto, que ya se contrastó con las fuentes en revisiones anteriores. Las celdas sin dato indican que la fuente no lo reporta en lo revisado; no se completaron con supuestos.")
T(["Autor y año", "País", "Datos", "Desenlace", "Métodos", "Resultado principal", "Aporte al proyecto"], [
 ["Matz et al. (2023)", "Estados Unidos", "50 095 estudiantes, 4 instituciones", "Retención y deserción", "Lineales y no lineales", "AUC promedio 0.78, máxima 0.88", "Predicción temprana transferible"],
 ["Woodruff (2026)", "Reino Unido", "2 031 registros", "Riesgo estudiantil", "Seis algoritmos, máquina de refuerzo explicable", "Exactitud 80.8 %, exhaustividad 68 %", "Apoyo proporcional en la priorización"],
 ["Valente (2024)", "Portugal", "Una universidad", "Rendimiento y abandono", "CatBoost en dos momentos", "Mejor desempeño tras el primer año", "Explicabilidad accionable"],
 ["Le Quy (2024)", "Varios", "Conjuntos educativos", "Diversos", "Métodos con equidad", "Resultados desiguales entre subgrupos", "Equidad como propiedad del sistema"],
 ["Setiawan et al. (2026)", "Revisión", "70 estudios", "Estatus académico", "Revisión sistemática", "La exactitud sola es insuficiente", "Métricas de clase minoritaria"],
 ["Vaarma y Li (2024)", "Finlandia", "Una universidad", "Abandono", "Tres modelos mensuales", "Importancia variable en el tiempo", "Diseño longitudinal"],
 ["Barzola (2019)", "Ecuador, ESPOL", "Ingresantes 2016-II a 2018-I", "Rendimiento", "Regresión lineal múltiple y CHAID", "Modelo propuesto para la consejería", "Variables socioeconómicas al ingreso"],
 ["Navarrete (2024)", "Perú", "2 979 de 6 022", "Rendimiento", "Red neuronal con ficha socioeconómica", "Errores no significativos", "Antecedente más próximo"],
 ["Salas y Caldas (2024)", "Perú, PUCP", "Datos administrativos y censales", "Rendimiento", "Aprendizaje automático", "Ensambles de árboles, en especial Random Forest; modelo de diez características", "Modelos con registros integrados"],
 ["Calatayud (2025)", "Perú, Puno", "Estudiantes de Matemática Básica", "Rendimiento", "Algoritmos supervisados", "CatBoost 80.97 %", "Factores socioeconómicos predictivos"],
 ["Quintana (2023)", "Perú", "329 casos", "Deserción", "CRISP-DM, cuatro algoritmos", "Árbol de decisión 76 %", "Variables de hogar y vivienda"],
 ["Anahua (2024)", "Perú", "400 registros", "Deserción", "Cuatro algoritmos", "Árbol de decisión destacado", "Seguimiento institucional"],
 ["Flores et al. (2022)", "Perú", "4 365 registros", "Deserción", "SMOTE y ocho algoritmos", "Random Forest, AUC 0.99", "Balanceo de clases"],
 ["Gutierrez-Pachas et al. (2023)", "Latinoamérica", "Seis departamentos, 13 años", "Abandono y momento", "Clasificación y supervivencia", "Heterogeneidad por departamento", "Equidad y temporalidad"],
 ["Polo (2024)", "Perú, Trujillo", "500 registros, 2012 a 2021", "Deserción", "CRISP-DM, cuatro algoritmos y ensamble por votación, partición 80 y 20", "Confiabilidad del 93 %, igual a dos modelos individuales", "Comparadores de ensamble"],
 ["Caselli (2021)", "Perú", "Sin dato", "Seguimiento académico", "Redes neuronales", "Precisión 98.97 %", "Aprendizaje profundo condicionado por datos"],
 ["Huerta (2020)", "Perú", "Beneficiarios de becas", "Rendimiento", "Documental, entrevista, encuesta", "Influencia socioeconómica directa", "Apoyo social y rendimiento"],
 ["Escobar-Mamani y Cuentas (2024)", "Perú, UNA Puno", "18 435 matriculados 2023-II", "Riesgo institucional", "Descriptivo e inferencial", "1 690 en riesgo, 9.17 %; 80.06 % varones", "Línea base local; contraste con el riesgo temprano"],
 ["Mendoza (2025)", "Perú, UNA Puno", "Admitidos 2023-I", "Rendimiento", "Estadística y aprendizaje automático", "Modelo predictivo", "Contexto local"],
 ["Mestas et al. (2025)", "Perú, Puno", "257 estudiantes", "Ingreso a la UNA", "Aprendizaje profundo y agrupamiento", "Predicción 58.36 % frente a 3.5 % real", "Riesgo de sobreestimación"],
 ["Mayta (2025)", "Perú, Puno", "Hogares ENAHO", "Pobreza", "Algoritmos supervisados", "Random Forest 92.11 %", "Variables del hogar"],
 ["Garcia (2026)", "Perú, UNA Puno", "199 estudiantes de amnistía, 2024", "Riesgo académico", "Correlacional, encuesta, Spearman", "ρ = 0.200, p = 0.005", "Vínculo entre vulnerabilidad y riesgo en la misma universidad"],
], [2.6, 1.6, 2.2, 1.8, 2.4, 2.6, 2.6], fs=7.5)
P("Vacío de conocimiento. En la literatura revisada no se encontraron evaluaciones de adaptación eficiente de parámetros sobre modelos preentrenados para tablas en la predicción del riesgo académico. Esto no prueba que no existan: la búsqueda no fue exhaustiva en todas las bases, por lo que el proyecto no afirma ser el primero.")

H("11. Coherencia metodológica")
T(["Elemento", "Contenido actual", "Verificación"], [
 ["Título", "DoRA para predecir el riesgo académico desde la vulnerabilidad socioeconómica", "Coherente: los predictores son solo de la ficha"],
 ["Problema general", "En qué medida DoRA permite predecir el riesgo frente a ajuste completo, LoRA y ensambles", "Coherente"],
 ["Objetivo general", "Evaluar DoRA para la predicción del riesgo académico", "Coherente"],
 ["Hipótesis general", "No inferioridad en AP con margen 0.05", "Es una hipótesis de no inferioridad, no causal"],
 ["Variables", "Sustantivas: vulnerabilidad y riesgo; experimentales: estrategia y desempeño", "Separadas en 7.3.3 y en la matriz"],
 ["Métricas", "AP primaria; F1, ROC, Brier", "Única definición de AP"],
 ["Prueba", "IC bilateral 95 %, t corregida, Holm", "Un solo procedimiento principal"],
], [3, 7, 5.5])

H("12. Trazabilidad de las fuentes incorporadas o verificadas en esta revisión")
T(["Afirmación", "Sección", "Fuente", "Ubicación", "Tipo", "Verificación"], [
 ["Nota mínima aprobatoria 11", "6.2", "UNA (2023)", "Art. 40, p. 32", "Normativa", "Leída en el PDF oficial"],
 ["Escala vigesimal 11 a 20 aprobatoria", "6.2", "UNA (2023)", "Art. 255.4, p. 106", "Normativa", "Leída en el PDF oficial"],
 ["Matrícula condicionada", "6.2", "UNA (2023); Ley 30220", "Art. 264, p. 113; art. 102, p. 69", "Normativa", "Leída en los PDF oficiales"],
 ["Aprobación con 11; inasistencia 00; reglamento específico", "6.2, 7.3", "UNA (2021)", "Arts. 29, 36 y 37", "Normativa", "Leída en el PDF oficial escaneado"],
 ["Observado y riesgo académico", "6.2", "UNA (2025)", "Arts. 44 y 45, PDF p. 16", "Normativa", "Leída en el PDF oficial"],
 ["1 690 de 18 435 en riesgo, 9.17 %", "5.3, 6.2", "Escobar-Mamani y Cuentas (2024)", "Resumen", "Empírica", "Resumen y metadatos de la revista; DOI resuelve"],
 ["Disociación de datos", "7.5", "MINJUSDH (2024)", "Art. 41", "Normativa", "Leída en el PDF oficial"],
 ["Fuga de información", "7.3", "Kapoor y Narayanan (2023)", "Patterns 4(9)", "Metodológica", "DOI resuelve"],
 ["Curva PR frente a ROC", "7.3.5", "Saito y Rehmsmeier (2015)", "PLOS ONE 10(3)", "Metodológica", "DOI resuelve"],
 ["AP frente a interpolación", "7.3.5", "Davis y Goadrich (2006)", "ICML, pp. 233–240", "Metodológica", "DOI resuelve"],
 ["Validación anidada", "7.3", "Cawley y Talbot (2010)", "JMLR 11", "Metodológica", "Página de la revista"],
 ["No inferioridad", "7.3.5", "Walker y Nowacki (2011); FDA (2016)", "JGIM 26(2); guía", "Metodológica", "DOI resuelve; guía FDA pendiente de abrir: el sitio no estaba permitido"],
], [3.6, 1.4, 3.0, 2.6, 1.8, 3.2], fs=8)
P("Pendientes de verificación: el texto completo de Escobar-Mamani y Cuentas (2024), del que solo se leyó el resumen; la guía de la FDA (2016), cuyo título y fecha coinciden con lo conocido pero no se abrió; y la fórmula oficial del promedio ponderado.")

H("13. Registro de cambios y justificación")
T(["Fecha", "Origen", "Cambio", "Justificación"], [
 ["20-12-2026", "Presidente del jurado", "Últimas oraciones del resumen y del abstract como resultados esperados; PE5 alineada con OE5", "Coherencia del resumen y de la triada problema, objetivo e hipótesis"],
 ["22-12-2026", "Primer miembro, obs. 1 y 7", "Trayectoria académica fuera de la Tabla 3", "El desenlace se construía con las mismas magnitudes"],
 ["22-12-2026", "Primer miembro, obs. 2", "Criterio principal y secundario con umbral 11", "Umbral y criterio principal declarados"],
 ["22-12-2026", "Primer miembro, obs. 3", "Riesgo como etiqueta binaria; la probabilidad solo ordena", "Distinguir desenlace y salida del modelo"],
 ["22-12-2026", "Primer miembro, obs. 4 y 5", "Métrica primaria y margen en las hipótesis; Friedman solo ordena", "La no inferioridad exige margen previo"],
 ["22-12-2026", "Primer miembro, obs. 6", "Validación anidada y presupuesto igual", "Comparación justa"],
 ["22-12-2026", "Primer miembro, obs. 8", "Inclusión por ficha registrada; plan de faltantes", "Eliminar la contradicción"],
 ["22-12-2026", "Primer miembro, obs. 9", "7.3.1 muestreo y 7.3.2 materiales", "Contenido acorde a los títulos de la plantilla"],
 ["22-12-2026", "Primer miembro, obs. 10", "Variables sustantivas y experimentales", "Dos niveles de análisis"],
 ["22-12-2026", "Encargo del autor", "Sustento normativo, tres sentidos del riesgo, ecuaciones Y y PPS, LoRA y DoRA, AP, hipótesis de no inferioridad", "Fundamentación verificable"],
 ["22-12-2026", "Encargo del autor", "Corte en el registro de la ficha y situaciones especiales", "Evitar fuga y etiquetas no observadas"],
 ["22-12-2026", "Encargo del autor", "IC bilateral 95 %, Holm, sensibilidad de margen y bootstrap", "Protocolo único y transparente"],
 ["22-12-2026", "Encargo del autor", "Antecedente de Escobar-Mamani y Cuentas (2024)", "Antecedente local sobre riesgo"],
 ["22-12-2026", "Encargo del autor", "Ética: reglamento de la Ley 29733, supervisión humana, datos seudonimizados en la nube", "Protección de datos"],
 ["22-12-2026", "Extensión", "Se retiraron Huang 2020, Dettmers 2023 y Kesgin 2025 en la versión anterior", "Mantener 20 hojas antes de esta ampliación"],
 ["22-12-2026", "Extensión", "Los 22 antecedentes se resumieron sin quitar autores; el texto extenso pasa a la sección 16 de este informe. Se acortaron la lista de bibliotecas, el financiamiento y frases repetidas", "Dejar el proyecto en 20 hojas en total, con bibliografía y matriz"],
 ["22-12-2026", "Encargo del autor", "Los datos se solicitarán formalmente con el proyecto aprobado. Se retiraron del planteamiento y de la muestra los porcentajes y el conteo de variables de la base parcial, que no tienen fuente citable; el problema local se sustenta con Escobar-Mamani y Cuentas (2024). n = 1 796 queda como tamaño previsto según información preliminar, suficiente mientras no baje de 376, mínimo luego recalculado en 378 con N = 20 213. En el cronograma la gestión y la solicitud pasan a enero", "Que toda cifra del proyecto tenga fuente citable"],
 ["22-12-2026", "Encargo del autor", "Población actualizada con los reportes de matriculados: N = 20 213 en 2026-I, 20 facultades; mínimo 377.01, redondeado a 378; 1 796 es el 8.89 %, con margen de error del 2.21 %. Se retiraron las 19 facultades y 43 programas, que venían de la base parcial. El 9.17 % de Escobar-Mamani y Cuentas conserva su denominador de 18 435", "Que N y el cálculo de muestra tengan fuente"],
 ["23-12-2026", "Encargo del autor", "Jordan (2019) reemplazado por Garcia (2026), antecedente local sobre factores socioeconómicos y riesgo académico; artículo de la EPG sobre las 20 hojas registrado", "Evitar una referencia no verificable"],
 ["23-12-2026", "Pendientes", "Verificación de antecedentes (sección 14.2); «criterios discrecionales» reemplazado por «no se ha documentado un instrumento», en resumen, abstract y planteamiento; .ris con las 69 referencias", "Que cada afirmación tenga respaldo"],
 ["22-12-2026", "Encargo del autor", "Validación temporal por cohortes solo si llega más de una convocatoria", "No prometer un análisis que los datos quizá no permitan"],
], [2.0, 3.0, 5.8, 4.7], fs=8)

H("14. Decisiones resueltas y abiertas")
P("Resueltas el 22-12-2026: el proyecto queda en 20 hojas en total, con bibliografía y matriz; la t corregida es la prueba principal y el bootstrap la comprobación; la validación anidada es la principal y la temporal por cohortes se añadirá solo si la universidad entrega más de una convocatoria. Sigue abierta la fórmula oficial del promedio ponderado, que se pedirá junto con los datos. El autor ubicó el sustento del límite: la Resolución Directoral N.° 0450-2020-DG-EPG-UNA-PUNO, del 8 de junio de 2020, que aprueba el Reglamento General de Investigación de la plataforma PILAR; su capítulo V, artículo 3, pide el proyecto en PDF «con un máximo de 20 páginas cumpliendo el formato». El texto no excluye la bibliografía ni los anexos; por precaución se cuentan dentro de las 20 hojas, como también recomienda el autor, hasta una aclaración oficial. Los seis reportes de matriculados de 2024-I a 2026-II que entregó el autor coinciden con los totales ya usados; ninguno indica la oficina emisora ni un enlace público, por lo que la cita sigue como reporte institucional no publicado.")

H("14.1 Matrícula por semestre, 2023-I a 2026-II", 2)
P("Totales obtenidos sumando los totales por facultad de los reportes de estadística de estudiantes matriculados, generados el 22-12-2026. Los reportes no traen total general ni indican la oficina que los emite. Los totales por facultad coinciden con la suma de las escuelas en los ocho semestres. Las 58 filas incluyen escuelas, secciones y especialidades; algunas tienen cero matriculados. Para 2023-II el reporte da 18 364, mientras que Escobar-Mamani y Cuentas (2024) usan 18 435 con la base del historial académico; el 9.17 % se mantiene con el denominador de su artículo. El autor encontró en el Portal de Transparencia un reporte oficial de 2024-II con 18 348 matriculados, mientras que el reporte usado aquí suma 18 351; en el portal solo se ubicaron publicados los reportes hasta 2023-II, no el de 2026-I.")
T(["Semestre", "Matriculados", "Facultades", "Filas con matrícula"], [
 ["2023-I", "18 502", "20", "38"], ["2023-II", "18 364", "20", "43"], ["2024-I", "18 093", "20", "44"], ["2024-II", "18 351", "20", "52"],
 ["2025-I", "18 927", "20", "50"], ["2025-II", "19 412", "20", "53"], ["2026-I", "20 213", "20", "56"], ["2026-II", "20 143", "20", "56"],
], [3.0, 3.5, 3.0, 4.0])
P("Cálculo con N = 20 213, Z = 1.96, p = q = 0.50 y e = 0.05: n = 377.01, que se redondea a 378. La muestra prevista de 1 796 equivale al 8.89 % de N, y su margen de error con corrección por población finita es del 2.21 %.")

H("14.2 Verificación de los antecedentes contra sus fuentes", 2)
P("Revisión del 23-12-2026. Se leyó el resumen oficial y, cuando hizo falta, el texto completo. Se corrigió lo que la fuente no confirma.")
T(["Antecedente", "Resultado", "Cambio"], [
 ["Matz et al. (2023), Woodruff (2026), Valente (2024), Le Quy (2024), Setiawan et al. (2026), Vaarma y Li (2024)", "Confirmados con el resumen oficial", "Ninguno"],
 ["Navarrete (2024), Caselli (2021), Mendoza (2025), Mayta (2025)", "Confirmados con el resumen del repositorio", "Ninguno"],
 ["Flores et al. (2022), Gutierrez-Pachas et al. (2023)", "Confirmados con el texto completo", "Ninguno"],
 ["Mestas et al. (2025)", "Cifras confirmadas; el resumen no menciona CRISP-DM", "Se cambió por minería de datos y agrupamiento jerárquico"],
 ["Polo (2024)", "No usó validación cruzada sino partición 80 y 20; el ensamble igualó, no superó, a dos modelos; no habla de desbalance; el título de la referencia no coincidía", "Antecedente y referencia corregidos"],
 ["Salas y Caldas (2024)", "El resumen no da 3 513 observaciones, 132 variables ni cohortes; no se pudo abrir el texto completo", "Se retiraron esas cifras"],
 ["Barzola (2019)", "Es una propuesta; no reporta la conclusión atribuida", "Antecedente reescrito"],
 ["Quintana (2023), Calatayud (2025), Anahua (2024)", "Corregidos en noviembre", "Ninguno"],
 ["Huerta (2020)", "Verificado por el autor en ALICIA-CONCYTEC: Tirzah Georgina Huerta Tamayo, tesis de maestría, UNASAM, 2020", "Se conserva; enlace cambiado al handle https://hdl.handle.net/20.500.14593/4344"],
 ["Jordan (2019)", "No se encontró la tesis citada; el enlace llevaba a otro trabajo", "Reemplazado por Garcia (2026), verificado en el repositorio de la UNA"],
 ["Quito (2020)", "Verificado por el autor en el repositorio de la Universidad San Pedro: 156 estudiantes, Pearson 0.824", "Se conserva"],
 ["Huanca (2017)", "Registro localizado por el autor en ALICIA; PDF no revisado", "Se conserva"],
], [5.5, 6.0, 4.5])

H("15. Figuras")
figs = [
 ("Figura_01_marco_normativo.png", "Marco normativo del riesgo académico", "Elaboración propia con base en la Ley N.° 30220 (2014, art. 102), UNA (2023, arts. 40, 255.4 y 264), UNA (2021, arts. 28 a 37) y UNA (2025, arts. 44 a 47)."),
 ("Figura_02_escala_evaluacion.png", "Escala oficial de evaluación", "Elaboración propia con base en UNA (2023, art. 255.4) y UNA (2021, art. 28)."),
 ("Figura_03_evolucion_dificultades.png", "Evolución conceptual de las dificultades académicas", "Elaboración propia con base en UNA (2023, art. 264) y UNA (2025, arts. 44 a 47)."),
 ("Figura_04_situacion_UNA_2023II.png", "Situación académica de la UNA Puno en 2023-II", "Elaboración propia con datos de Escobar-Mamani y Cuentas (2024). Corresponde al riesgo institucional, no al riesgo temprano de este proyecto."),
 ("Figura_05_comparacion_criterios.png", "Comparación de los criterios operacionales", "Elaboración propia con valores hipotéticos exclusivamente ilustrativos."),
 ("Figura_06_diagrama_temporal.png", "Diagrama temporal de predicción", "Elaboración propia."),
 ("Figura_07_arquitectura_ajuste_fino.png", "Ajuste fino completo, LoRA y DoRA", "Elaboración propia a partir de Hu et al. (2022) y Liu et al. (2024)."),
 ("Figura_08_arquitectura_solucion.png", "Arquitectura general de la solución", "Elaboración propia."),
 ("Figura_09_flujo_metodologico.png", "Flujo metodológico experimental", "Elaboración propia."),
 ("Figura_10_validacion_anidada.png", "Validación cruzada anidada", "Elaboración propia con base en Cawley y Talbot (2010)."),
 ("Figura_11_curva_precision_exhaustividad.png", "Curva de precisión y exhaustividad", "Elaboración propia con valores hipotéticos; no son resultados de la tesis."),
 ("Figura_12_no_inferioridad.png", "Regla de decisión de no inferioridad", "Elaboración propia con valores hipotéticos, con base en Walker y Nowacki (2011)."),
 ("Figura_13_sensibilidad_margen.png", "Análisis de sensibilidad al margen", "Elaboración propia con valores hipotéticos."),
 ("Figura_14_plantilla_eficiencia.png", "Plantilla de eficiencia computacional", "Plantilla vacía, sin resultados."),
 ("Figura_15_operacionalizacion.png", "Esquema de operacionalización de variables", "Elaboración propia. Las flechas indican predicción, no causalidad."),
]
for i, (a, t, n) in enumerate(figs, 1):
    FIGURA(i, a, t, n)

H("Referencias")
for ref in [
 "Cawley, G. C., y Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent selection bias in performance evaluation. Journal of Machine Learning Research, 11(70), 2079–2107. https://www.jmlr.org/papers/v11/cawley10a.html",
 "Davis, J., y Goadrich, M. (2006). The relationship between precision-recall and ROC curves. En Proceedings of the 23rd International Conference on Machine Learning (pp. 233–240). ACM. https://doi.org/10.1145/1143844.1143874",
 "Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. Journal of Machine Learning Research, 7(1), 1–30. https://www.jmlr.org/papers/v7/demsar06a.html",
 "Escobar-Mamani, F., y Cuentas Yupanqui, S. R. (2024). Situación académica de estudiantes con matrícula regular y en riesgo académico en la Universidad Nacional del Altiplano, 2023-II. Journal of Humanities Titicaca, 3(1), 66–88. https://doi.org/10.70123/jht.7",
 "Food and Drug Administration. (2016). Non-inferiority clinical trials to establish effectiveness: Guidance for industry. U.S. Department of Health and Human Services. https://www.fda.gov/regulatory-information/search-fda-guidance-documents/non-inferiority-clinical-trials",
 "Hollmann, N., Müller, S., Purucker, L., Krishnakumar, A., Körfer, M., Hoo, S. B., Schirrmeister, R. T., y Hutter, F. (2025). Accurate predictions on small data with a tabular foundation model. Nature, 637(8045), 319–326. https://doi.org/10.1038/s41586-024-08328-6",
 "Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., y Chen, W. (2022). LoRA: Low-rank adaptation of large language models. International Conference on Learning Representations. https://openreview.net/forum?id=nZeVKeeFYf9",
 "Kapoor, S., y Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. Patterns, 4(9), Artículo 100804. https://doi.org/10.1016/j.patter.2023.100804",
 "Le Quy, T. (2024). Fairness-aware machine learning in educational data mining [Tesis doctoral, Leibniz University Hannover, Alemania]. https://doi.org/10.15488/15832",
 "Ley N.° 30220. (2014). Ley Universitaria. Edición oficial del Ministerio de Justicia y Derechos Humanos, 2023. https://cdn.www.gob.pe/uploads/document/file/5639775/4994649-29-12-23_libroleyuniversitaria-final.pdf",
 "Liu, S.-Y., Wang, C.-Y., Yin, H., Molchanov, P., Wang, Y.-C. F., Cheng, K.-T., y Chen, M.-H. (2024). DoRA: Weight-decomposed low-rank adaptation. En Proceedings of the 41st International Conference on Machine Learning (pp. 32100–32121). PMLR. https://proceedings.mlr.press/v235/liu24bn.html",
 "Ministerio de Justicia y Derechos Humanos. (2024). Decreto Supremo N.° 016-2024-JUS, que aprueba el Reglamento de la Ley N.° 29733. https://www.gob.pe/institucion/anpd/normas-legales/6554453-n-016-2024-jus",
 "Nadeau, C., y Bengio, Y. (2003). Inference for the generalization error. Machine Learning, 52(3), 239–281. https://doi.org/10.1023/A:1024068626366",
 "Saito, T., y Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10(3), Artículo e0118432. https://doi.org/10.1371/journal.pone.0118432",
 "Universidad Nacional del Altiplano. (2021). Reglamento de evaluación del aprendizaje 2021 (Resolución Rectoral N.° 2359-2021-R-UNA). https://transparencia.unap.edu.pe/web/wp-content/uploads/2022/11/RR-2359-2021-R-UNA-con-REGLAMENTO-2.pdf",
 "Universidad Nacional del Altiplano. (2023). Estatuto Universidad Nacional del Altiplano 2023. https://transparencia.unap.edu.pe/web/wp-content/uploads/2023/12/ESTATUTO-2023-UNA-PUNO.pdf",
 "Universidad Nacional del Altiplano. (2025). Reglamento de matrícula del sistema curricular flexible por competencias (Resolución Rectoral N.° 0974-2025-R-UNA). https://transparencia.unap.edu.pe/web/wp-content/uploads/2025/04/RR-0974-2025-R-UNA-con-REGLAMENTO.pdf",
 "Walker, E., y Nowacki, A. S. (2011). Understanding equivalence and noninferiority testing. Journal of General Internal Medicine, 26(2), 192–196. https://doi.org/10.1007/s11606-010-1513-8",
]:
    p = doc.add_paragraph(ref); p.paragraph_format.left_indent = Cm(1.27); p.paragraph_format.first_line_indent = Cm(-1.27)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
import json
H("Anexo. Texto extenso de los antecedentes")
P("Versión completa de los 22 antecedentes antes de resumirlos para el límite de 20 hojas. Sirve para la sustentación y para el informe final de tesis, donde no rige ese límite.")
for a in json.loads((Path(__file__).resolve().parent / "antecedentes_extensos.json").read_text(encoding="utf8")):
    P(a)
doc.save(OUT)
print("informe guardado en", OUT)
