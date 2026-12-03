"""Single source of truth: clips, English narration (voice) and Spanish subtitles.
Texts copied exactly from the approved brief (docs/brief.pdf)."""

# (scene id, clip file, english narration, spanish subtitle)
SCENES = [
    ("01", "01.mp4", "Far away, in a little country called Paraguay, there are hearts that beat a little faster every time your birthday draws near.",
     "Muy lejos, en un pequeño país llamado Paraguay, hay corazones que laten un poquito más rápido cada vez que se acerca tu cumpleaños."),
    ("02", "02.mp4", "Among the blossoms, a little fairy awakens, holding all the hugs we've been saving just for you.",
     "Entre las flores, una pequeña hada despierta, guardando todos los abrazos que teníamos reservados solo para ti."),
    ("03", "03.mp4", "By the river, another awakens with our deepest wish: that you stay healthy… and that your heart is always at peace.",
     "Junto al río, otra despierta con nuestro deseo más profundo: que tengas salud… y que tu corazón siempre esté en paz."),
    ("04", "04.mp4", "Deep in the forest, a third fairy gathers every smile we dream of seeing on your face.",
     "En lo profundo del bosque, una tercera hada reúne cada sonrisa que soñamos ver en tu rostro."),
    ("05", "05.mp4", "And among the stars, the last fairy keeps our brightest hopes… for every dream still waiting for you.",
     "Y entre las estrellas, la última hada guarda nuestras esperanzas más brillantes… para cada sueño que todavía te espera."),
    ("06", "06.mp4", "They all know why they've awakened. Today, someone we love so much celebrates another year of life… you.",
     "Todas saben por qué han despertado. Hoy, alguien a quien queremos muchísimo celebra un año más de vida… tú."),
    ("07", "07.mp4", "We can't be there to hug you ourselves… so these little fairies will carry the love of all of us to you.",
     "No podemos estar ahí para abrazarte… así que estas haditas te llevarán el amor de todas nosotras."),
    ("08", "08.mp4", "Four little lights, carrying the wishes of so many hearts, come together to create something only love can make.",
     "Cuatro pequeñas luces, llevando los deseos de muchos corazones, se unen para crear algo que solo el amor puede hacer."),
    ("09", "09.mp4", "A letter… holding everything our hearts have always wanted to tell you.",
     "Una carta… que guarda todo lo que nuestros corazones siempre quisieron decirte."),
    ("11", "11.mp4", "Across oceans, through clouds, beneath the same sky… carrying our love, mile after mile, all the way to you.",
     "A través de océanos, entre las nubes, bajo el mismo cielo… llevando nuestro amor, kilómetro tras kilómetro, hasta ti."),
    ("12", "12.mp4", "Until at last, they reach the place you call home, where a piece of our hearts has always lived.",
     "Hasta que, por fin, llegan al lugar al que llamas hogar, donde siempre ha vivido un pedacito de nuestros corazones."),
    ("13", "13.mp4", "And there you are… not knowing that a little piece of magic is about to find you.",
     "Y allí estás tú… sin saber que un pedacito de magia está a punto de encontrarte."),
    ("14", "14.mp4", "A gift from hearts that may be far away… but have never been far from you.",
     "Un regalo de corazones que quizás estén lejos… pero que nunca han estado lejos de ti."),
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
