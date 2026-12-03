"""Single source of truth: clips, English narration (voice) and Spanish subtitles.
Texts copied exactly from the approved brief (docs/brief.pdf)."""

# (scene id, clip file, english narration, spanish subtitle)
SCENES = [
    ("01", "01.mp4", "Far away, in a little corner of the world called Paraguay, something magical happens whenever a very special day approaches.",
     "Muy lejos, en un pequeño rincón del mundo llamado Paraguay, algo mágico sucede cada vez que se acerca un día muy especial."),
    ("02", "02.mp4", "Among the blossoms, a little fairy awakens, carrying all the hugs we wish we could give.",
     "Entre las flores, una pequeña hada despierta, llevando todos los abrazos que quisiéramos dar."),
    ("03", "03.mp4", "By the river, another awakens, carrying our wishes for peaceful days and a healthy, beautiful life.",
     "Junto al río, otra despierta, llevando nuestros deseos de días tranquilos y una vida hermosa y llena de salud."),
    ("04", "04.mp4", "Deep within the forest, a third fairy gathers all the smiles we hope to see on your face.",
     "En lo profundo del bosque, una tercera hada reúne todas las sonrisas que esperamos ver en tu rostro."),
    ("05", "05.mp4", "And among the stars, the last fairy collects our brightest hopes for all the dreams you have yet to fulfill.",
     "Y entre las estrellas, la última hada recoge nuestras esperanzas más brillantes para todos los sueños que aún te quedan por cumplir."),
    ("06", "06.mp4", "They all know why they have awakened. Today, someone very precious is celebrating another year of life.",
     "Todas saben por qué han despertado. Hoy, alguien muy especial celebra un año más de vida."),
    ("07", "07.mp4", "And because we cannot be there ourselves, they have a very special mission.",
     "Y como nosotras no podemos estar allí personalmente, ellas tienen una misión muy especial."),
    ("08", "08.mp4", "Four little lights, carrying countless wishes, come together to create something beautiful.",
     "Cuatro pequeñas luces, llevando incontables deseos, se unen para crear algo hermoso."),
    ("09", "09.mp4", "A letter filled with everything our hearts wish to say.",
     "Una carta llena de todo lo que nuestros corazones desean decir."),
    ("11", "11.mp4", "Across oceans, through clouds and beneath the same sky, they carry our love thousands of miles away.",
     "A través de océanos, entre las nubes y bajo el mismo cielo, llevan nuestro amor a miles de kilómetros de distancia."),
    ("12", "12.mp4", "Until finally, they reach the place where a piece of our hearts has always lived.",
     "Hasta que finalmente llegan al lugar donde siempre ha vivido un pedacito de nuestros corazones."),
    ("13", "13.mp4", "And there she is, unaware that a little piece of magic is about to find her.",
     "Y allí está ella, sin imaginar que un pedacito de magia está a punto de encontrarla."),
    ("14", "14.mp4", "A gift from people who may be far away, but whose hearts are always close.",
     "Un regalo de personas que quizás estén lejos, pero cuyos corazones siempre están cerca."),
    ("15", "15.mp4", None, None),          # Becky unfolds the letter -> parchment
    ("16-18", "16-18.mp4", None, None),    # hug, farewell, star: music only
]

# Approved letter: (id, english, spanish). Narrated in English, written on the parchment,
# Spanish only as subtitles in the lower zone.
LETTER = [
    ("L01", "Dear Becky,", "Querida Becky:"),
    ("L02", "Today, we wish we could be by your side, celebrating your life and giving you the warmest hug.",
     "Hoy quisiéramos estar a tu lado, celebrando tu vida y dándote el abrazo más cálido."),
    ("L03", "But when distance keeps us apart, our little fairies awaken, carrying everything our hearts wish to give you.",
     "Pero cuando la distancia nos separa, nuestras haditas despiertan, llevando todo aquello que nuestros corazones desean entregarte."),
    ("L04", "On your special day, we wish you good health, genuine happiness, peaceful days and countless dreams come true.",
     "En tu día especial, te deseamos mucha salud, felicidad sincera, días tranquilos e innumerables sueños cumplidos."),
    ("L05", "Beyond every achievement and every spotlight, may you always feel loved, valued and free to be yourself.",
     "Más allá de cada logro y de cada reflector, que siempre te sientas amada, valorada y libre de ser tú misma."),
    ("L06", "May life give you back all the happiness you have brought into ours.",
     "Que la vida te devuelva toda la felicidad que has traído a la nuestra."),
    ("L07", "And whenever we cannot be there, may our little fairies remind you that somewhere in Paraguay, there are hearts celebrating your existence.",
     "Y cada vez que no podamos estar ahí, que nuestras haditas te recuerden que, en algún lugar de Paraguay, hay corazones que celebran tu existencia."),
    ("L08", "Happy birthday, our precious Becky.", "Feliz cumpleaños, nuestra querida Becky."),
    ("L09", "With all our love,", "Con todo nuestro amor,"),
    ("L10", "Your Angels from Paraguay.", "Tus Angels de Paraguay."),
]

# Parchment pages: groups of letter lines shown together (one or two sentences, ~20-35 words)
PAGES = [["L01", "L02"], ["L03"], ["L04"], ["L05"], ["L06"], ["L07"], ["L08", "L09", "L10"]]

# Closing reflection over clip 16-18: (id, english, spanish, clip moment)
OUTRO = [
    ("E1", "In fairy tales, magic always finds its way to the princess.",
     "En los cuentos de hadas, la magia siempre encuentra el camino hacia la princesa.", "hug"),
    ("E2", "And in our story, whenever distance keeps us from being by your side, our little fairies will awaken again.",
     "Y en nuestra historia, cada vez que la distancia nos impida estar a tu lado, nuestras haditas volverán a despertar.", "farewell"),
    ("E3", "Because even thousands of miles away, love will always find its way to you.",
     "Porque, incluso a miles de kilómetros, el amor siempre encontrará el camino hacia ti.", "star"),
]

FINAL = ["Happy Birthday, Becky", "From Paraguay to Thailand, with all our love.", "Becky’s Angels Paraguay."]

# pronunciation helpers (screen text unchanged)
SPOKEN = {"L01": "Dear Becky.", "L10": "Your Angels, from Paraguay."}
