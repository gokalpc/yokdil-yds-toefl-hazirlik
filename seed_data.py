"""İlk açılışta boş veritabanını örnek kelime, soru ve okuma parçalarıyla doldurur."""
from __future__ import annotations

from database import Database

# (word, pos, meaning_tr, synonyms, example, tag)
WORDS = [
    # --- YÖKDİL-Fen
    ("deplete", "verb", "tüketmek, azaltmak", "exhaust, drain, use up",
     "Excessive irrigation can deplete groundwater reserves within a few decades.", "YÖKDİL-Fen"),
    ("emit", "verb", "yaymak, salmak", "release, discharge, give off",
     "Stars emit enormous amounts of electromagnetic radiation.", "YÖKDİL-Fen"),
    ("yield", "verb", "(ürün/sonuç) vermek, sağlamak", "produce, generate, provide",
     "The modified catalyst yielded a significantly higher reaction rate.", "YÖKDİL-Fen"),
    ("inherent", "adj", "doğasında olan, içsel", "intrinsic, innate, built-in",
     "Measurement errors are inherent in any experimental procedure.", "YÖKDİL-Fen"),
    ("substantial", "adj", "önemli, kayda değer, büyük", "considerable, significant, sizeable",
     "The study found a substantial increase in ocean surface temperatures.", "YÖKDİL-Fen"),
    ("hypothesis", "noun", "hipotez, varsayım", "assumption, theory, premise",
     "The researchers designed a series of experiments to test their hypothesis.", "YÖKDİL-Fen"),
    ("accumulate", "verb", "birikmek, biriktirmek", "amass, gather, collect",
     "Heavy metals tend to accumulate in the tissues of marine organisms.", "YÖKDİL-Fen"),
    ("precipitate", "verb", "hızlandırmak, tetiklemek; çökelmek", "trigger, hasten, bring about",
     "A sudden drop in pressure may precipitate a chain reaction in the system.", "YÖKDİL-Fen"),
    ("feasible", "adj", "uygulanabilir, mümkün", "viable, practicable, achievable",
     "Large-scale carbon capture is technically feasible but still very expensive.", "YÖKDİL-Fen"),
    ("subsequently", "adv", "daha sonra, ardından", "later, afterwards, thereafter",
     "The samples were frozen and subsequently analysed in the laboratory.", "YÖKDİL-Fen"),
    ("thereby", "adv", "böylece, bu sayede", "thus, hence, in this way",
     "Plants absorb carbon dioxide, thereby reducing its concentration in the air.", "YÖKDİL-Fen"),
    ("whereas", "conj", "oysa, -iken (karşıtlık)", "while, although, but",
     "Metals conduct electricity well, whereas most plastics act as insulators.", "YÖKDİL-Fen"),
    ("albeit", "conj", "-e rağmen, gerçi", "although, though, even though",
     "The new method is effective, albeit slower than the conventional one.", "YÖKDİL-Fen"),
    ("carry out", "phrasal verb", "yürütmek, gerçekleştirmek", "conduct, perform, execute",
     "The team carried out more than two hundred trials before publishing the results.", "YÖKDİL-Fen"),
    ("break down", "phrasal verb", "parçalanmak, ayrışmak", "decompose, disintegrate, degrade",
     "Enzymes break down complex molecules into simpler compounds.", "YÖKDİL-Fen"),
    ("account for", "phrasal verb", "açıklamak; (oranını) oluşturmak", "explain, constitute, make up",
     "Fossil fuels account for nearly eighty percent of global energy consumption.", "YÖKDİL-Fen"),
    ("give rise to", "phrasal verb", "yol açmak, neden olmak", "cause, lead to, generate",
     "Small genetic mutations can give rise to entirely new traits.", "YÖKDİL-Fen"),
    ("deteriorate", "verb", "kötüleşmek, bozulmak", "worsen, decline, degrade",
     "Without proper storage, the chemical samples deteriorate rapidly.", "YÖKDİL-Fen"),
    ("abundant", "adj", "bol, bereketli", "plentiful, ample, copious",
     "Hydrogen is the most abundant element in the universe.", "YÖKDİL-Fen"),
    ("scarce", "adj", "kıt, az bulunan", "rare, insufficient, sparse",
     "Fresh water is becoming increasingly scarce in arid regions.", "YÖKDİL-Fen"),
    ("negligible", "adj", "ihmal edilebilir, önemsiz", "insignificant, trivial, minor",
     "The effect of air resistance was negligible in this experiment.", "YÖKDİL-Fen"),
    ("consequently", "adv", "sonuç olarak, bu nedenle", "therefore, as a result, hence",
     "The enzyme was denatured; consequently, the reaction stopped.", "YÖKDİL-Fen"),
    ("unprecedented", "adj", "eşi görülmemiş, emsalsiz", "unparalleled, unheard-of, novel",
     "The region experienced an unprecedented rise in sea level.", "YÖKDİL-Fen"),
    # --- YÖKDİL-Sağlık
    ("impair", "verb", "bozmak, zayıflatmak", "damage, weaken, diminish",
     "Chronic sleep deprivation can impair memory and concentration.", "YÖKDİL-Sağlık"),
    ("chronic", "adj", "kronik, süreğen", "persistent, long-lasting, recurrent",
     "Chronic inflammation is linked to a range of serious diseases.", "YÖKDİL-Sağlık"),
    ("susceptible", "adj", "yatkın, duyarlı", "vulnerable, prone, liable",
     "Elderly patients are more susceptible to respiratory infections.", "YÖKDİL-Sağlık"),
    ("alleviate", "verb", "hafifletmek, dindirmek", "relieve, ease, mitigate",
     "The new drug alleviates pain without causing drowsiness.", "YÖKDİL-Sağlık"),
    ("onset", "noun", "başlangıç (hastalık vb.)", "beginning, start, outbreak",
     "Early diagnosis can delay the onset of severe symptoms.", "YÖKDİL-Sağlık"),
    # --- YÖKDİL-Sosyal
    ("advocate", "verb", "savunmak, desteklemek", "support, champion, endorse",
     "Many economists advocate higher investment in public education.", "YÖKDİL-Sosyal"),
    ("disparity", "noun", "eşitsizlik, farklılık", "inequality, gap, discrepancy",
     "The report highlights the disparity between urban and rural incomes.", "YÖKDİL-Sosyal"),
    ("undermine", "verb", "zayıflatmak, baltalamak", "weaken, erode, sabotage",
     "Corruption can undermine public trust in institutions.", "YÖKDİL-Sosyal"),
    ("prevalent", "adj", "yaygın, hâkim", "widespread, common, prevailing",
     "This belief was prevalent among nineteenth-century historians.", "YÖKDİL-Sosyal"),
    # --- YDS
    ("comprehensive", "adj", "kapsamlı", "thorough, extensive, complete",
     "The ministry published a comprehensive review of the education system.", "YDS"),
    ("ambiguous", "adj", "belirsiz, muğlak", "unclear, vague, equivocal",
     "The wording of the contract was ambiguous and led to a dispute.", "YDS"),
    ("reluctant", "adj", "isteksiz, gönülsüz", "unwilling, hesitant, disinclined",
     "Many firms are reluctant to invest during periods of uncertainty.", "YDS"),
    ("inevitably", "adv", "kaçınılmaz olarak", "unavoidably, necessarily, inescapably",
     "Rapid growth inevitably puts pressure on natural resources.", "YDS"),
    ("put forward", "phrasal verb", "öne sürmek, ileri sürmek", "propose, suggest, submit",
     "Darwin put forward the theory of natural selection in 1859.", "YDS"),
    ("provided that", "conj", "şartıyla, -mesi koşuluyla", "if, on condition that, as long as",
     "The results are reliable provided that the sample is large enough.", "YDS"),
    # --- TOEFL
    ("ubiquitous", "adj", "her yerde bulunan", "omnipresent, pervasive, widespread",
     "Plastic particles have become ubiquitous in marine environments.", "TOEFL"),
    ("corroborate", "verb", "doğrulamak, desteklemek", "confirm, verify, substantiate",
     "New fossil evidence corroborates the earlier hypothesis.", "TOEFL"),
    ("enhance", "verb", "artırmak, geliştirmek", "improve, boost, augment",
     "Regular exercise enhances cognitive performance.", "TOEFL"),
    ("erode", "verb", "aşınmak, aşındırmak", "wear away, corrode, wear down",
     "Strong winds gradually erode the exposed rock surfaces.", "TOEFL"),
    ("dormant", "adj", "uykuda, etkin olmayan", "inactive, inert, latent",
     "The volcano had been dormant for more than three centuries.", "TOEFL"),
    ("paradigm", "noun", "paradigma, model", "model, framework, pattern",
     "The discovery led to a paradigm shift in modern physics.", "TOEFL"),
]

# (exam_type, category, stem, [options], correct, explanation)
QUESTIONS = [
    ("YÖKDİL-Fen", "Vocabulary",
     "Prolonged drought has severely ---- the water supply of the region, forcing authorities to impose strict rationing.",
     ["depleted", "enhanced", "yielded", "corroborated", "advocated"], "A",
     "Uzun süreli kuraklık bölgenin su kaynağını ciddi biçimde 'tüketmiş' (depleted) ve yetkilileri katı bir karneye zorlamıştır. "
     "enhanced (artırmak), yielded (sağlamak), corroborated (doğrulamak) ve advocated (savunmak) anlamca uymaz."),
    ("YÖKDİL-Sağlık", "Vocabulary",
     "Although the side effects of the drug were initially considered ----, later studies revealed serious risks for elderly patients.",
     ["abundant", "negligible", "ubiquitous", "reluctant", "comprehensive"], "B",
     "'Although' zıtlık kurar: başta yan etkiler 'önemsiz/ihmal edilebilir' (negligible) sanıldı, ancak sonra ciddi riskler ortaya çıktı."),
    ("YÖKDİL-Sosyal", "Vocabulary",
     "Critics argue that the new policy may ---- public trust in democratic institutions rather than strengthen it.",
     ["undermine", "alleviate", "emit", "yield", "accumulate"], "A",
     "'rather than strengthen it' (güçlendirmek yerine) ifadesi zıt anlamlı bir fiil ister: undermine = zayıflatmak, baltalamak."),
    ("YDS", "Vocabulary",
     "The committee's report was so ---- that different members interpreted its conclusions in entirely opposite ways.",
     ["comprehensive", "ambiguous", "abundant", "dormant", "chronic"], "B",
     "so ... that yapısı sonuç bildirir: rapor o kadar 'muğlak' (ambiguous) idi ki üyeler sonuçları tamamen zıt biçimde yorumladı."),
    ("YÖKDİL-Fen", "Grammar/Tenses",
     "Since the invention of the electron microscope, scientists ---- structures far smaller than a single cell.",
     ["observed", "had observed", "have been able to observe", "will observe", "were observing"], "C",
     "'Since + geçmişteki bir başlangıç noktası' geçmişten bugüne süren durumu anlatır ve Present Perfect ister: have been able to observe."),
    ("YDS", "Grammar/Tenses",
     "By the time the rescue team arrived, the fire ---- most of the forest.",
     ["destroys", "has destroyed", "had destroyed", "was destroying", "will have destroyed"], "C",
     "'By the time + Past Simple' yapısında ana cümlede, geçmişteki o andan önce tamamlanmış eylem için Past Perfect kullanılır: had destroyed."),
    ("YÖKDİL-Sağlık", "Grammar/Tenses",
     "The new vaccine ---- on thousands of volunteers before it was approved for public use.",
     ["tests", "has tested", "was tested", "is testing", "had tested"], "C",
     "Aşı test edilen nesnedir, bu yüzden edilgen (passive) yapı gerekir. 'before it was approved' geçmiş zamanı gösterir: was tested."),
    ("YÖKDİL-Fen", "Grammar/Tenses",
     "Had the engineers detected the crack earlier, the bridge ----.",
     ["would not have collapsed", "will not collapse", "does not collapse", "did not collapse", "has not collapsed"], "A",
     "'Had + V3' devrik yapısı Type 3 koşul cümlesidir (If the engineers had detected...). Sonuç kısmı 'would have + V3' olur."),
    ("YÖKDİL-Fen", "Conjunctions",
     "---- some bacteria are harmful to humans, the vast majority are either harmless or beneficial.",
     ["Because", "Although", "Unless", "As soon as", "So that"], "B",
     "İki cümle arasında zıtlık var (bazıları zararlı / çoğu zararsız). Zıtlık bağlacı: Although."),
    ("YDS", "Conjunctions",
     "The experiment had to be repeated ---- the initial measurements were contaminated by external light.",
     ["even though", "whereas", "since", "unless", "so as to"], "C",
     "İkinci cümle birincinin nedenidir; 'since' burada 'çünkü' anlamındadır. 'so as to' fiil (V1) alır, cümle alamaz."),
    ("YÖKDİL-Sağlık", "Conjunctions",
     "Patients may be discharged early ---- their vital signs remain stable for 48 hours.",
     ["provided that", "in spite of", "whereas", "so that", "despite"], "A",
     "Koşul bildiren 'provided that' (-mesi şartıyla) uygundur. 'in spite of / despite' isim alır, cümle alamaz."),
    ("YÖKDİL-Fen", "Sentence Completion",
     "If global temperatures continue to rise at the current rate, ----.",
     ["polar ice sheets had melted much faster",
      "sea levels will rise significantly by the end of the century",
      "many coastal cities would have been flooded",
      "scientists predicted a mild winter",
      "carbon emissions were reduced last year"], "B",
     "'If + Present Simple' Type 1 koşul cümlesidir; sonuç kısmında 'will + V1' gelir. Anlamca da sıcaklık artışının sonucu deniz seviyesinin yükselmesidir."),
    ("YDS", "Sentence Completion",
     "----, the researchers were unable to replicate the results of the original study.",
     ["Even though they followed the exact same procedure",
      "Since the study was widely praised",
      "As the results were accurate",
      "Unless the data are reliable",
      "So that the theory could be tested"], "A",
     "Aynı prosedürü uygulamalarına rağmen sonuçları tekrarlayamadılar: zıtlık (Even though). Diğer seçenekler anlam veya zaman uyumu sağlamaz."),
    ("YÖKDİL-Sosyal", "Sentence Completion",
     "Urbanization has brought many economic opportunities; ----.",
     ["however, it has also widened the disparity between rich and poor neighbourhoods",
      "therefore rural populations had been growing rapidly",
      "because cities are crowded",
      "whereas economic growth was negligible",
      "so that people moved to villages"], "A",
     "Noktalı virgülden sonra olumlu ifadeye karşıt bir bilgi beklenir; 'however' ile eşitsizliğin arttığı söylenir. Zaman uyumu da (has brought / has widened) doğrudur."),
    ("YDS", "Cloze Test",
     "Honeybees play a vital role in agriculture ---- they pollinate a large proportion of the world's food crops.",
     ["because", "although", "unless", "despite", "whereas"], "A",
     "İkinci cümle arıların neden önemli olduğunu açıklar: neden-sonuç bağlacı 'because'."),
    ("YÖKDİL-Fen", "Cloze Test",
     "Volcanic eruptions can release large quantities of sulfur dioxide into the stratosphere, where it forms tiny droplets ---- reflect sunlight back into space.",
     ["that", "who", "whose", "where", "what"], "A",
     "'droplets' cansız bir isimdir ve ardından fiil (reflect) gelir; özne konumundaki relative pronoun 'that/which' gerekir."),
    ("YÖKDİL-Sağlık", "Cloze Test",
     "Regular physical activity reduces the risk of heart disease. ----, it improves mood and sleep quality.",
     ["Moreover", "Nevertheless", "Otherwise", "Instead", "On the contrary"], "A",
     "İkinci cümle birinciye ek bir fayda ekler; ekleme bağlacı 'Moreover' (ayrıca, üstelik) uygundur."),
    ("YDS", "Reading/Inference",
     "Some scientists argue that the extinction of large mammals at the end of the last Ice Age was caused mainly by climate change. "
     "Others, however, point out that these extinctions often coincided with the arrival of humans in new regions.\n\n"
     "According to the passage, ----.",
     ["all scientists agree that humans caused the extinctions",
      "the cause of the extinctions is still a matter of debate",
      "climate change had no effect on large mammals",
      "humans arrived long after the extinctions",
      "large mammals survived the Ice Age"], "B",
     "Parçada iki farklı görüş (iklim değişikliği / insanların gelişi) sunulur; yani neden hâlâ tartışma konusudur."),
    # --- TOEFL (4 şık)
    ("TOEFL", "Vocabulary",
     "\"Smartphones have become ubiquitous in modern society.\"\nThe word \"ubiquitous\" is closest in meaning to",
     ["expensive", "widespread", "dangerous", "temporary"], "B",
     "ubiquitous = her yerde bulunan, yaygın → widespread."),
    ("TOEFL", "Vocabulary",
     "\"Recent excavations corroborate the theory that the city was abandoned suddenly.\"\nThe word \"corroborate\" is closest in meaning to",
     ["contradict", "confirm", "replace", "ignore"], "B",
     "corroborate = doğrulamak, desteklemek → confirm."),
    ("TOEFL", "Grammar/Tenses",
     "Neither the students nor the professor ---- aware of the schedule change.",
     ["were", "was", "have been", "are"], "B",
     "'Neither ... nor' yapısında fiil, kendisine en yakın özneye (the professor, tekil) uyar: was."),
    ("TOEFL", "Conjunctions",
     "The bridge was closed for repairs; ----, commuters had to take a longer route.",
     ["consequently", "although", "despite", "whereas"], "A",
     "İkinci cümle birincinin sonucudur; noktalı virgülden sonra sonuç bağlacı 'consequently' gelir."),
    ("TOEFL", "Sentence Completion",
     "Erosion occurs when wind and water ---- soil particles from one place to another.",
     ["carry", "carries", "carrying", "to carry"], "A",
     "Özne çoğul (wind and water) ve geniş zaman cümlesi: carry."),
    ("TOEFL", "Reading/Inference",
     "Desert plants such as cacti store water in thick stems and have spines instead of leaves, which reduces water loss.\n\n"
     "What can be inferred about leaves from the passage?",
     ["They cause plants to lose water.", "They store large amounts of water.",
      "They protect plants from animals.", "They are found only in deserts."], "A",
     "Yaprak yerine diken olmasının su kaybını azalttığı söyleniyor; buradan yaprakların su kaybına yol açtığı çıkarılır."),
]

PASSAGES = [
    {
        "title": "Antibiotic Resistance",
        "exam_type": "YÖKDİL-Sağlık",
        "body": (
            "Antibiotics are among the most significant medical discoveries of the twentieth century. "
            "Before their widespread introduction in the 1940s, common bacterial infections such as pneumonia "
            "and tuberculosis frequently proved fatal. However, the effectiveness of these drugs is now seriously "
            "threatened by a phenomenon known as antibiotic resistance.\n\n"
            "Resistance arises through natural selection. When a population of bacteria is exposed to an antibiotic, "
            "most cells are killed, but a few may carry genetic mutations that allow them to survive. These survivors "
            "subsequently multiply, and the resistant trait is passed on to the next generation. Moreover, bacteria can "
            "exchange genetic material directly with one another, thereby spreading resistance genes even across "
            "different species.\n\n"
            "Human behaviour has greatly accelerated this process. Antibiotics are often prescribed for viral infections "
            "such as the common cold, against which they are entirely ineffective. Patients frequently stop taking their "
            "medication as soon as they feel better, which allows the more resistant bacteria to survive. In addition, "
            "large quantities of antibiotics are used in livestock farming, not to treat disease but to promote faster growth.\n\n"
            "The consequences are alarming. Infections that were once easily treatable now require longer hospital stays "
            "and more expensive drugs, and in some cases no effective treatment remains. Health experts therefore advocate "
            "a comprehensive strategy that includes more careful prescribing, better hygiene in hospitals, and investment "
            "in the development of new classes of antibiotics. Without such measures, they warn, modern medicine could "
            "return to a situation resembling the pre-antibiotic era."
        ),
        "questions": [
            ("According to the passage, antibiotic resistance develops mainly because ----.",
             ["antibiotics are effective against viral infections",
              "some bacteria survive due to genetic mutations and pass them on",
              "bacteria cannot exchange genetic material",
              "antibiotics were introduced in the 1940s",
              "hospitals use too few antibiotics"], "B",
             "İkinci paragrafta direncin doğal seçilimle oluştuğu; mutasyon taşıyan birkaç bakterinin hayatta kalıp çoğaldığı ve bu özelliği aktardığı anlatılır."),
            ("It is stated in the passage that stopping medication too early ----.",
             ["helps patients recover faster",
              "prevents the spread of viral infections",
              "allows the more resistant bacteria to survive",
              "reduces the cost of hospital treatment",
              "has no effect on bacterial populations"], "C",
             "Üçüncü paragraf: '...stop taking their medication as soon as they feel better, which allows the more resistant bacteria to survive.'"),
            ("The word \"advocate\" in the last paragraph is closest in meaning to ----.",
             ["reject", "support", "delay", "question", "measure"], "B",
             "advocate = savunmak, desteklemek → support."),
            ("The main purpose of the passage is to ----.",
             ["explain how antibiotic resistance arises and why it is a serious problem",
              "describe the history of tuberculosis",
              "argue that antibiotics should be banned in farming entirely",
              "compare viral and bacterial infections",
              "praise the pharmaceutical industry"], "A",
             "Parça direncin nasıl oluştuğunu, insan davranışının etkisini ve sonuçlarını anlatır; ana amaç A şıkkıdır."),
        ],
    },
    {
        "title": "Coral Reefs and Ocean Acidification",
        "exam_type": "YÖKDİL-Fen",
        "body": (
            "Coral reefs cover less than one percent of the ocean floor, yet they support roughly a quarter of all known "
            "marine species. Reefs are built by tiny animals called polyps, which secrete skeletons of calcium carbonate. "
            "Over thousands of years, these skeletons accumulate to form massive structures that provide food and shelter "
            "for fish, molluscs and countless other organisms.\n\n"
            "Most reef-building corals live in a close partnership with microscopic algae that inhabit their tissues. "
            "The algae carry out photosynthesis and supply the coral with up to ninety percent of its energy, while the "
            "coral provides the algae with protection and nutrients. This relationship, however, is highly sensitive to "
            "environmental change. When water temperatures rise even one or two degrees above the normal summer maximum, "
            "the corals expel their algae and turn white, a process known as bleaching. Although bleached corals are not "
            "dead, they are starving, and if high temperatures persist, they eventually die.\n\n"
            "A second, less visible threat is ocean acidification. The oceans absorb about a quarter of the carbon dioxide "
            "that humans release into the atmosphere. When carbon dioxide dissolves in seawater, it forms carbonic acid, "
            "which lowers the pH of the water and reduces the amount of carbonate available to marine organisms. As a "
            "result, corals find it increasingly difficult to build their skeletons, and existing reefs may begin to erode.\n\n"
            "Scientists warn that unless greenhouse gas emissions are substantially reduced, a large proportion of the "
            "world's reefs could disappear within this century. Some researchers are experimenting with breeding "
            "heat-tolerant corals, but most agree that such efforts can only complement, not replace, global action on "
            "climate change."
        ),
        "questions": [
            ("According to the passage, coral bleaching occurs when ----.",
             ["corals produce too much calcium carbonate",
              "algae inside the coral die from lack of sunlight",
              "corals expel their algae as a result of high water temperatures",
              "the pH of seawater increases",
              "fish stop feeding on reefs"], "C",
             "İkinci paragraf: sıcaklık normalin 1-2 derece üstüne çıktığında mercanlar alglerini dışarı atar ve beyazlar (bleaching)."),
            ("It can be inferred from the passage that bleached corals ----.",
             ["are already dead",
              "can recover if temperatures return to normal in time",
              "produce more energy than healthy corals",
              "are not affected by acidification",
              "no longer need algae"], "B",
             "'Bleached corals are not dead... if high temperatures persist, they eventually die' ifadesinden, sıcaklık zamanında düşerse toparlanabilecekleri çıkarılır."),
            ("Which of the following is NOT mentioned in the passage as an effect of ocean acidification?",
             ["The pH of seawater decreases", "Less carbonate is available to organisms",
              "Corals struggle to build their skeletons", "Existing reefs may erode",
              "Water temperatures rise"], "E",
             "Sıcaklık artışı ağarmanın nedeni olarak anlatılır; asitlenmenin etkileri arasında sayılmaz."),
            ("The author's attitude towards breeding heat-tolerant corals can best be described as ----.",
             ["enthusiastic", "cautious", "hostile", "indifferent", "mocking"], "B",
             "Bu çabaların küresel iklim eylemini yalnızca 'tamamlayabileceği, yerine geçemeyeceği' belirtilir: temkinli (cautious) bir tutum."),
        ],
    },
    {
        "title": "The Origins of Writing",
        "exam_type": "TOEFL",
        "body": (
            "Writing is generally believed to have emerged independently in at least three regions of the world: "
            "Mesopotamia, China and Mesoamerica. The earliest known system, developed by the Sumerians in southern "
            "Mesopotamia around 3200 BCE, did not begin as a means of recording language. Instead, it grew out of a "
            "practical need to keep track of goods.\n\n"
            "For centuries before the invention of writing, Mesopotamian traders used small clay tokens of various shapes "
            "to represent quantities of commodities such as grain and livestock. These tokens were sometimes sealed inside "
            "hollow clay envelopes to prevent tampering. Because the contents could not be seen without breaking the "
            "envelope, people began pressing the tokens into its soft outer surface before sealing it. Eventually, scholars "
            "argue, accountants realized that the impressions alone were sufficient, and the tokens themselves became "
            "unnecessary.\n\n"
            "The resulting marks on flat clay tablets gradually became more abstract. Scribes used a reed stylus to make "
            "wedge-shaped impressions, which is why the script is known today as cuneiform, from the Latin word for "
            "\"wedge.\" Over time, signs came to represent not only objects but also sounds, which allowed scribes to record "
            "names, laws, letters and eventually literature such as the Epic of Gilgamesh.\n\n"
            "Learning cuneiform required years of training, and literacy remained limited to a small professional class. "
            "Nevertheless, the invention of writing transformed society by making it possible to store information beyond "
            "the limits of human memory and to administer increasingly complex states."
        ),
        "questions": [
            ("According to paragraph 1, the earliest writing system was originally developed in order to",
             ["record religious stories", "keep track of goods and trade",
              "communicate with other regions", "teach children to read"], "B",
             "Birinci paragraf: yazı 'a practical need to keep track of goods' ihtiyacından doğmuştur."),
            ("Why did people press tokens into the surface of the clay envelopes?",
             ["To decorate the envelopes", "To show the contents without breaking the envelope",
              "To make the envelopes stronger", "To create a new language for scribes"], "B",
             "İçerik zarf kırılmadan görülemediği için jetonlar dış yüzeye bastırılmıştır."),
            ("The word \"sufficient\" in paragraph 2 is closest in meaning to",
             ["adequate", "expensive", "confusing", "temporary"], "A",
             "sufficient = yeterli → adequate."),
            ("What can be inferred about literacy in ancient Mesopotamia?",
             ["Most people could read and write.", "It was mainly restricted to trained specialists.",
              "It was forbidden by law.", "It could be learned in a few weeks."], "B",
             "Son paragraf: okuryazarlık yıllarca eğitim gerektiriyordu ve küçük bir profesyonel sınıfla sınırlıydı."),
        ],
    },
]


def seed(db: Database, force: bool = False) -> bool:
    """Veritabanı boşsa örnek verileri ekler. Ekleme yapıldıysa True döner."""
    if not force and not db.is_empty():
        return False
    for w in WORDS:
        db.add_word(*w)
    for exam, cat, stem, opts, correct, expl in QUESTIONS:
        db.add_question(exam, cat, stem, opts, correct, expl)
    for p in PASSAGES:
        pid = db.add_passage(p["title"], p["body"], p["exam_type"])
        for stem, opts, correct, expl in p["questions"]:
            db.add_question(p["exam_type"], "Reading/Inference", stem, opts, correct, expl,
                            passage_id=pid)
    if db.get_setting("daily_goal") is None:
        db.set_setting("daily_goal", 20)
    return True


if __name__ == "__main__":
    database = Database()
    print("Örnek veriler eklendi." if seed(database) else "Veritabanı zaten dolu.")
