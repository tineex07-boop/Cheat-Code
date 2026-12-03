"""Single source of truth for narration and bilingual texts.
Each line: (id, english, spanish). English is narrated; both are shown on screen."""

TITLE_EN = "A Little Magic from Far Away"
TITLE_ES = "Un poquito de magia desde muy lejos"

LINES = {
    "s01": ("Once upon a time, in a little country at the heart of South America, something extraordinary was about to happen.",
            "Érase una vez, en un pequeño país en el corazón de Sudamérica, donde algo extraordinario estaba a punto de suceder."),
    "s02": ("Among the blossoms, a little fairy awakened, carrying the warmth of a thousand hearts.",
            "Entre las flores, una pequeña hada despertó llevando consigo la calidez de mil corazones."),
    "s03": ("Beside a mighty river, another fairy gathered the gentle magic of its waters, wishing for a life filled with health and peace.",
            "Junto a un majestuoso río, otra hada recogió la delicada magia de sus aguas, deseando una vida llena de salud y paz."),
    "s04": ("Deep within an enchanted forest, a third fairy kept a little light alive, even in the darkest nights.",
            "En lo profundo de un bosque encantado, una tercera hada mantenía viva una pequeña luz, incluso en las noches más oscuras."),
    "s05": ("And from the stars descended the last fairy, bringing the kind of happiness that makes ordinary moments unforgettable.",
            "Y desde las estrellas descendió la última hada, trayendo esa felicidad que convierte los momentos cotidianos en recuerdos inolvidables."),
    "s06": ("One night, a mysterious emerald star appeared. It was calling them all, for somewhere far away, a very special day was approaching.",
            "Una noche, apareció una misteriosa estrella esmeralda. Las estaba llamando a todas, porque en algún lugar muy lejano se acercaba un día muy especial."),
    "s07": ("Without hesitation, they followed the light, each carrying a wish that was meant for someone very special.",
            "Sin dudarlo, siguieron aquella luz, llevando cada una un deseo destinado a alguien muy especial."),
    "s08": ("Beneath an ancient enchanted tree, the four fairies gathered with a single purpose: to create a gift that no ordinary magic could ever make.",
            "Bajo un antiguo árbol encantado, las cuatro hadas se reunieron con un único propósito: crear un regalo que ninguna magia ordinaria podría hacer."),
    "s09a": ("Love, so she would never forget how deeply she is loved.",
             "Amor, para que nunca olvide cuánto la queremos."),
    "s09b": ("Health, so she may enjoy every beautiful moment life has yet to offer.",
             "Salud, para que pueda disfrutar de cada hermoso momento que la vida aún tiene por ofrecerle."),
    "s09c": ("Hope, so her dreams may always shine brighter than her fears.",
             "Esperanza, para que sus sueños siempre brillen más que sus miedos."),
    "s09d": ("And happiness, for all the little moments that make life beautiful.",
             "Y felicidad, para todos esos pequeños momentos que hacen hermosa la vida."),
    "s10": ("Together, their wishes became something more powerful than any spell: a little letter filled with an extraordinary amount of love.",
            "Juntos, sus deseos se transformaron en algo más poderoso que cualquier hechizo: una pequeña carta llena de una extraordinaria cantidad de amor."),
    "s11": ("But the most important part of their journey was still waiting for them.",
            "Pero la parte más importante de su viaje todavía las estaba esperando."),
    "s12": ("They crossed oceans, chased the sunset, and followed the stars. Because no distance could ever be greater than the love they carried.",
            "Cruzaron océanos, persiguieron el atardecer y siguieron las estrellas. Porque ninguna distancia podría ser más grande que el amor que llevaban consigo."),
    "s13": ("Until at last, they reached a beautiful kingdom on the other side of the world.",
            "Hasta que, finalmente, llegaron a un hermoso reino al otro lado del mundo."),
    "s14": ("There lived a princess named Becky, whose light had reached hearts in places she had never imagined.",
            "Allí vivía una princesa llamada Becky, cuya luz había llegado a corazones en lugares que jamás había imaginado."),
    "s15": ("And on the eve of her birthday, four little angels arrived with a secret.",
            "Y en vísperas de su cumpleaños, cuatro pequeños ángeles llegaron con un secreto."),
    "s16": ("They had brought her no crown, no jewels, and no treasures. Only something that had travelled farther than any of them could have imagined.",
            "No le habían traído una corona, ni joyas, ni tesoros. Solo algo que había viajado más lejos de lo que cualquiera de ellas habría imaginado."),
    "s17": ("And as she opened the letter, she discovered that the greatest magic had been there all along.",
            "Y al abrir la carta, descubrió que la magia más grande había estado allí desde el principio."),
    "s19": ("And perhaps that is what real magic is: being loved, even by hearts you have never met.",
            "Y quizás en eso consista la verdadera magia: ser amada, incluso por corazones que nunca has conocido."),
    "s20": ("In every fairytale, magic finds the princess. In ours, it travelled across the world just to find you.",
            "En cada cuento de hadas, la magia encuentra a la princesa. En el nuestro, atravesó el mundo solo para encontrarte a ti."),
}

# Letter (scene 18): (id, english, spanish, effect)
LETTER = [
    ("L01", "Dear Becky,", "Querida Becky:", "title"),
    ("L02", "If you ever wonder how far your light has travelled, look beyond the stars. Somewhere, thousands of miles away, in a little country called Paraguay, there are hearts that smile simply because you exist.",
            "Si alguna vez te preguntas hasta dónde ha llegado tu luz, mira más allá de las estrellas. En algún lugar, a miles de kilómetros, en un pequeño país llamado Paraguay, hay corazones que sonríen simplemente porque existes.", None),
    ("L03", "Today, we wish we could give you four little pieces of magic.",
            "Hoy quisiéramos regalarte cuatro pequeños pedacitos de magia.", None),
    ("L04", "LOVE, so that even on the days when you feel alone, you remember how deeply loved you are.",
            "AMOR, para que incluso en aquellos días en los que te sientas sola, recuerdes cuánto te queremos.", "love"),
    ("L05", "HEALTH, because beyond every dream, every achievement and every wish, what matters most to us is knowing that you are well. May your body be healthy, your mind be at peace, and your heart always find a safe place to rest.",
            "SALUD, porque más allá de cada sueño, cada logro y cada deseo, lo que más nos importa es saber que estás bien. Que tu cuerpo tenga salud, tu mente encuentre paz y tu corazón siempre tenga un lugar seguro donde descansar.", "health"),
    ("L06", "HOPE, so that your dreams always shine brighter than your fears.",
            "ESPERANZA, para que tus sueños siempre brillen más que tus miedos.", "hope"),
    ("L07", "HAPPINESS, not only in your greatest achievements, but also in the quiet moments when you can simply be yourself.",
            "FELICIDAD, no solo en tus mayores logros, sino también en esos pequeños momentos de calma en los que puedes ser simplemente tú.", "happiness"),
    ("L08", "We are proud of the artist you have become, but above all, we celebrate the person behind every character, every stage and every spotlight.",
            "Estamos orgullosas de la artista en la que te has convertido, pero, por encima de todo, celebramos a la persona detrás de cada personaje, cada escenario y cada luz que te ilumina.", None),
    ("L09", "You don't have to shine every day to be our star. You don't have to be perfect to be loved.",
            "No tienes que brillar todos los días para ser nuestra estrella. No tienes que ser perfecta para ser amada.", "quiet"),
    ("L10", "If life ever forgets to remind you how special you are, we hope this little letter finds its way back to your heart.",
            "Si alguna vez la vida olvida recordarte lo especial que eres, esperamos que esta pequeña carta encuentre nuevamente el camino hacia tu corazón.", None),
    ("L11", "And if we could make just one wish upon a star tonight, it would be for you to receive all the happiness you have unknowingly given us.",
            "Y si esta noche pudiéramos pedir un solo deseo a una estrella, sería que recibieras toda la felicidad que, sin saberlo, nos has regalado.", "star"),
    ("L12", "May your next chapter be written with love, filled with beautiful memories, and, above all, be entirely yours.",
            "Que tu próximo capítulo esté escrito con amor, lleno de hermosos recuerdos y, sobre todo, que sea completamente tuyo.", None),
    ("L13", "Happy birthday, our princess.", "Feliz cumpleaños, nuestra princesa.", "title"),
    ("L14", "No matter how far away we are, somewhere beneath the same sky, your Angels will always be wishing you well.",
            "Sin importar lo lejos que estemos, en algún lugar bajo el mismo cielo, tus Angels siempre estarán deseándote lo mejor.", None),
    ("L15", "With all our love, from the heart of South America.", "Con todo nuestro amor, desde el corazón de Sudamérica.", None),
    ("L16", "Becky's Angels Paraguay", "", "signature"),
]

FINAL_TEXTS = [("Happy Birthday, Becky!", "¡Feliz cumpleaños, Becky!"),
               ("From Paraguay, with love.", "Desde Paraguay, con amor.")]
FANDOM = "Becky's Angels Paraguay"

# Spoken variants where pronunciation needs help (text on screen is unchanged)
SPOKEN = {"L16": "Becky's Angels, Paraguay.", "L01": "Dear Becky."}
