"""
Générateur HTML Tangy Form UNIFIÉ - VERSION 2.1 (CORRIGÉE RTL)
=====================================================
Gère EGRA et EGMA avec 'items' UNIQUEMENT
Correction: Passage systématique de rtl_style dans RADIO_BUTTONS
"""

import uuid
import json
from templates import *


# ============================================================================
# TRADUCTIONS MULTILINGUES
# ============================================================================

INSTRUCTIONS = {
    'en': {
        'general_instructions': {
            'title': 'General Instructions',
            'rapport': 'It is important to establish a playful and relaxed rapport with the children to be assessed, via some simple initial conversation about topics of interest to the child. The child should perceive the following assessment almost as a game to be enjoyed rather than as a severe situation.',
            'location_label': 'Please select below'
        },
        'letter_knowledge': {
            'intro': """<p><strong>Here is a page full of letters of the alphabet. Please tell me the name of the letters.</strong></p>
<p><strong>1. For example, the name of this letter is [point to first letter]</strong></p>
<p><strong>Now you try: tell me the name of this letter [point to second letter]:</strong></p>
<p><strong>[If correct:] Good!</strong></p>
<p><strong>[If incorrect:] The name of this letter is...</strong></p>
<p><strong>Do you understand what you are supposed to do? When I say, "begin," start here [point to first letter]. Point to each letter as you tell me the name of the letters as best as you can. I will keep quiet and listen to you, unless you need help. I will tell you when to stop. Ready? Begin.</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'syllable_reading': {
            'intro': """<p><strong>Here is a page full of syllables. Please tell me the sound of the syllables.</strong></p>
<p><strong>1. For example, the sound of this syllable is [point to first item]</strong></p>
<p><strong>Now you try: tell me the sound of this syllable [point to second item]:</strong></p>
<p><strong>[If correct:] Good!</strong></p>
<p><strong>[If incorrect:] The sound of this syllable is...</strong></p>
<p><strong>Do you understand what you are supposed to do? When I say, "begin," start here [point to first item]. Point to each syllable as you tell me its sound as best as you can. I will tell you when to stop. Ready? Begin.</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'phoneme_blending': {
            'intro': """<p><strong>I am going to say a word in parts. I want you to put it together and tell me what the word is.</strong></p>
<p><strong>After I say it, put the parts together and say the word.</strong></p>
<p><strong>Do you understand what you need to do?</strong></p>
<p><strong>Listen carefully, put the parts together and say the word</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'phoneme_segmentation': {
            'intro': """<p><strong>I am going to say a word. After I say it, tell me the letter sounds you hear.</strong></p>
<p><strong>Do you understand what you need to do?</strong></p>
<p><strong>What are the letter sounds you hear in the word</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'familiar_word': {
            'intro': """<p><strong>Here are some words. I would like you to read me as many words as you can (do not spell the words, but read them).</strong></p>
<p><strong>If you cannot read a word skip it and continue with the next word. Do you understand what are you supposed to do? When I say, "begin," START HERE (point to first word) and read the words as best as you can. Point to each word as you read it. I will keep quiet and listen to you, unless you need help. I will tell you when to stop. Ready? Begin.</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'non_word_reading': {
            'intro': """<p><strong>Here are some made-up words. I would like you to read me as many words as you can. These words are not real words.</strong></p>
<p><strong>If you cannot read a word skip it and continue with the next word. Do you understand what are you supposed to do? When I say, "begin," START HERE (point to first word) and read the words as best as you can. Point to each word as you read it. I will tell you when to stop. Ready? Begin.</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'listening_comprehension': {
            'intro': """<p><strong>I am going to read you a story aloud TWICE and then ask you some questions about the story. If you don't know the answer to a question, you should say so.</strong></p>
<p><strong>You have to listen carefully.</strong></p>
<p><strong>Are you ready? I'm going to start.</strong></p>""",
            'questions_intro': '<p><strong>Now I am going to ask you a few questions about the story you just heard.</strong></p>',
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'passage_reading_and_comprehension': {
            'intro': """<p><strong>Here is a short story. I want you to read this aloud. When I say "begin," read the story as best as you can. I will keep quiet and listen to you, unless you need help. I will ask you to stop after one minute.</strong></p>
<p><strong>You may read the story silently for yourself once more. When you finish, I will ask you some questions about what you have read. Do you understand what you are supposed to do? When I say "begin," read the story. Ready? Begin.</strong></p>""",
            'questions_intro': '<p><strong>Now I am going to ask you a few questions about the story you just read. Try to answer the questions as best you can.</strong></p>',
            'end': '<p><strong>Thank you! You have completed all the reading tasks!</strong></p>'
        },
        'number_identification': {
            'intro': """<p><strong>Here is a page full of numbers. Please tell me the name of each number.</strong></p>
<p><strong>When I say "begin," start here and tell me the numbers. Ready? Begin.</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'number_discrimination': {
            'intro': """<p><strong>I am going to show you pairs of numbers. Tell me which number is bigger.</strong></p>
<p><strong>For example, which is bigger: 5 or 8?</strong></p>
<p><strong>Correct! 8 is bigger than 5.</strong></p>
<p><strong>Now let's try some more.</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'missing_number': {
            'intro': """<p><strong>I am going to show you some number patterns with one number missing.</strong></p>
<p><strong>Tell me which number is missing.</strong></p>
<p><strong>For example: 1, 2, __, 4. What number is missing?</strong></p>
<p><strong>Correct! 3 is missing.</strong></p>
<p><strong>Now let's try some more.</strong></p>""",
            'end': '<p><strong>Thank you! Let us try another exercise!</strong></p>'
        },
        'addition': {
            'intro': """<p><strong>Now I want you to solve some addition problems.</strong></p>
<p><strong>I will show you problems like 2 + 3.</strong></p>
<p><strong>Tell me the answer as quickly as you can.</strong></p>
<p><strong>Ready? Let's begin.</strong></p>""",
            'end': '<p><strong>Thank you!</strong></p>'
        },
        'subtraction': {
            'intro': """<p><strong>Now I want you to solve some subtraction problems.</strong></p>
<p><strong>I will show you problems like 5 - 2.</strong></p>
<p><strong>Tell me the answer as quickly as you can.</strong></p>
<p><strong>Ready? Let's begin.</strong></p>""",
            'end': '<p><strong>Thank you!</strong></p>'
        },
        'word_problems': {
            'intro': """<p><strong>Now I am going to read you some word problems.</strong></p>
<p><strong>Listen carefully and tell me the answer.</strong></p>""",
            'end': '<p><strong>Thank you! You have completed all the word problems!</strong></p>'
        },
        'observation_checklist': {
            'intro': """<p><strong>Observation Checklist</strong></p>
<p>Please check all strategies or behaviors that the student used during the assessment.</p>""",
            'end': '<p><strong>Thank you for completing the observation!</strong></p>'
        }
    },
    'fr': {
        'general_instructions': {
            'title': 'Instructions Générales',
            'rapport': "Il est important d'établir un rapport ludique et détendu avec les enfants à évaluer, via une conversation initiale simple sur des sujets qui intéressent l'enfant. L'enfant devrait percevoir l'évaluation suivante presque comme un jeu agréable plutôt que comme une situation sévère.",
            'location_label': 'Veuillez sélectionner ci-dessous'
        },
        'letter_knowledge': {
            'intro': """<p><strong>Voici une page pleine de lettres de l'alphabet. Dis-moi le nom des lettres.</strong></p>
<p><strong>1. Par exemple, le nom de cette lettre est [pointer la première lettre]</strong></p>
<p><strong>Maintenant essaie : dis-moi le nom de cette lettre [pointer la deuxième lettre] :</strong></p>
<p><strong>[Si correct :] Bien !</strong></p>
<p><strong>[Si incorrect :] Le nom de cette lettre est...</strong></p>
<p><strong>Comprends-tu ce que tu dois faire ? Quand je dirai "commence", commence ici [pointer la première lettre]. Pointe chaque lettre en me disant le nom des lettres du mieux que tu peux. Je vais rester silencieux et t'écouter, sauf si tu as besoin d'aide. Je te dirai quand arrêter. Prêt ? Commence.</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'syllable_reading': {
            'intro': """<p><strong>Voici une page pleine de syllabes. Dis-moi le son de chaque syllabe.</strong></p>
<p><strong>1. Par exemple, le son de cette syllabe est [pointer la première syllabe]</strong></p>
<p><strong>Maintenant essaie : dis-moi le son de cette syllabe [pointer la deuxième syllabe] :</strong></p>
<p><strong>[Si correct :] Bien !</strong></p>
<p><strong>[Si incorrect :] Le son de cette syllabe est...</strong></p>
<p><strong>Comprends-tu ce que tu dois faire ? Quand je dirai "commence", commence ici [pointer la première syllabe]. Pointe chaque syllabe en me disant le son du mieux que tu peux. Je te dirai quand arrêter. Prêt ? Commence.</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'phoneme_blending': {
            'intro': """<p><strong>Je vais dire un mot en parties. Je veux que tu les assembles et me dises quel est le mot.</strong></p>
<p><strong>Après que je l'aie dit, assemble les parties et dis le mot.</strong></p>
<p><strong>Comprends-tu ce que tu dois faire ?</strong></p>
<p><strong>Écoute attentivement, assemble les parties et dis le mot</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'phoneme_segmentation': {
            'intro': """<p><strong>Je vais dire un mot. Après que je l'aie dit, dis-moi les sons de lettres que tu entends.</strong></p>
<p><strong>Comprends-tu ce que tu dois faire ?</strong></p>
<p><strong>Quels sont les sons de lettres que tu entends dans le mot</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'familiar_word': {
            'intro': """<p><strong>Voici des mots. J'aimerais que tu me lises autant de mots que tu peux (n'épelle pas les mots, mais lis-les).</strong></p>
<p><strong>Si tu ne peux pas lire un mot, saute-le et continue avec le mot suivant. Comprends-tu ce que tu dois faire ? Quand je dirai "commence", COMMENCE ICI (pointer le premier mot) et lis les mots du mieux que tu peux. Pointe chaque mot en le lisant. Je vais rester silencieux et t'écouter, sauf si tu as besoin d'aide. Je te dirai quand arrêter. Prêt ? Commence.</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'non_word_reading': {
            'intro': """<p><strong>Voici des mots inventés. J'aimerais que tu me lises autant de mots que tu peux. Ce ne sont pas de vrais mots.</strong></p>
<p><strong>Si tu ne peux pas lire un mot, saute-le et continue avec le mot suivant. Comprends-tu ce que tu dois faire ? Quand je dirai "commence", COMMENCE ICI (pointer le premier mot) et lis les mots du mieux que tu peux. Je te dirai quand arrêter. Prêt ? Commence.</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'listening_comprehension': {
            'intro': """<p><strong>Je vais te lire une histoire à haute voix DEUX FOIS puis je te poserai quelques questions sur l'histoire. Si tu ne connais pas la réponse à une question, tu dois le dire.</strong></p>
<p><strong>Tu dois écouter attentivement.</strong></p>
<p><strong>Es-tu prêt ? Je vais commencer.</strong></p>""",
            'questions_intro': "<p><strong>Maintenant je vais te poser quelques questions sur l'histoire que tu viens d'entendre.</strong></p>",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'passage_reading_and_comprehension': {
            'intro': """<p><strong>Voici une courte histoire. Je veux que tu la lises à haute voix. Quand je dirai "commence", lis l'histoire du mieux que tu peux. Je vais rester silencieux et t'écouter, sauf si tu as besoin d'aide. Je te demanderai d'arrêter après une minute.</strong></p>
<p><strong>Tu peux relire l'histoire silencieusement pour toi une fois de plus. Quand tu auras fini, je te poserai quelques questions sur ce que tu as lu. Comprends-tu ce que tu dois faire ? Quand je dirai "commence", lis l'histoire. Prêt ? Commence.</strong></p>""",
            'questions_intro': "<p><strong>Maintenant je vais te poser quelques questions sur l'histoire que tu viens de lire. Essaie de répondre aux questions du mieux que tu peux.</strong></p>",
            'end': '<p><strong>Merci ! Tu as terminé toutes les tâches de lecture !</strong></p>'
        },
        'number_identification': {
            'intro': """<p><strong>Voici une page pleine de nombres. Dis-moi le nom de chaque nombre.</strong></p>
<p><strong>Quand je dirai "commence", commence ici et dis-moi les nombres. Prêt ? Commence.</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'number_discrimination': {
            'intro': """<p><strong>Je vais te montrer des paires de nombres. Dis-moi quel nombre est plus grand.</strong></p>
<p><strong>Par exemple, lequel est plus grand : 5 ou 8 ?</strong></p>
<p><strong>Correct ! 8 est plus grand que 5.</strong></p>
<p><strong>Maintenant essayons d'autres.</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'missing_number': {
            'intro': """<p><strong>Je vais te montrer des suites de nombres avec un nombre manquant.</strong></p>
<p><strong>Dis-moi quel nombre manque.</strong></p>
<p><strong>Par exemple : 1, 2, __, 4. Quel nombre manque ?</strong></p>
<p><strong>Correct ! 3 manque.</strong></p>
<p><strong>Maintenant essayons d'autres.</strong></p>""",
            'end': '<p><strong>Merci ! Essayons un autre exercice !</strong></p>'
        },
        'addition': {
            'intro': """<p><strong>Maintenant je veux que tu résolves des problèmes d'addition.</strong></p>
<p><strong>Je vais te montrer des problèmes comme 2 + 3.</strong></p>
<p><strong>Dis-moi la réponse aussi vite que tu peux.</strong></p>
<p><strong>Prêt ? Commençons.</strong></p>""",
            'end': '<p><strong>Merci !</strong></p>'
        },
        'subtraction': {
            'intro': """<p><strong>Maintenant je veux que tu résolves des problèmes de soustraction.</strong></p>
<p><strong>Je vais te montrer des problèmes comme 5 - 2.</strong></p>
<p><strong>Dis-moi la réponse aussi vite que tu peux.</strong></p>
<p><strong>Prêt ? Commençons.</strong></p>""",
            'end': '<p><strong>Merci !</strong></p>'
        },
        'word_problems': {
            'intro': """<p><strong>Maintenant je vais te lire des problèmes écrits.</strong></p>
<p><strong>Écoute attentivement et dis-moi la réponse.</strong></p>""",
            'end': '<p><strong>Merci ! Tu as terminé tous les problèmes écrits !</strong></p>'
        },
        'observation_checklist': {
            'intro': """<p><strong>Liste d'Observation</strong></p>
<p>Veuillez cocher toutes les stratégies ou comportements que l'élève a utilisés pendant l'évaluation.</p>""",
            'end': "<p><strong>Merci d'avoir terminé l'observation !</strong></p>"
        }
    },
    'ar': {
        'general_instructions': {
            'title': 'تعليمات عامة',
            'rapport': 'من المهم إنشاء علاقة مرحة ومريحة مع الأطفال المراد تقييمهم، من خلال محادثة أولية بسيطة حول مواضيع تهم الطفل. يجب أن ينظر الطفل إلى التقييم التالي تقريباً كلعبة ممتعة بدلاً من موقف صارم.',
            'location_label': 'يرجى الاختيار أدناه'
        },
        'letter_knowledge': {
            'intro': """<p><strong>هذه صفحة مليئة بحروف الأبجدية. من فضلك أخبرني باسم الحروف.</strong></p>
<p><strong>1. على سبيل المثال، اسم هذا الحرف هو [أشر إلى الحرف الأول]</strong></p>
<p><strong>الآن حاول: أخبرني باسم هذا الحرف [أشر إلى الحرف الثاني]:</strong></p>
<p><strong>[إذا كان صحيحاً:] جيد!</strong></p>
<p><strong>[إذا كان خاطئاً:] اسم هذا الحرف هو...</strong></p>
<p><strong>هل تفهم ما يجب عليك فعله؟ عندما أقول "ابدأ"، ابدأ من هنا [أشر إلى الحرف الأول]. أشر إلى كل حرف بينما تخبرني باسم الحروف بأفضل ما يمكنك. سأبقى صامتاً وأستمع إليك، إلا إذا كنت بحاجة إلى مساعدة. سأخبرك متى تتوقف. مستعد؟ ابدأ.</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'syllable_reading': {
            'intro': """<p><strong>هذه الصفحة مليئة بالأحرف. رجاء انطق صوت كل حرف. فعلى سبيل المثال اسم صوت الحرف "سَ" ( أشر إلى الحرف سَ) هو "سَ" ، الآن حاول انت. أنطق لي أنت صوت هذا الحرف ( اطلب من التلميذ/ التلميذة أن ينطق صوت كُ ) . فإذا استطاع التلميذ/التلميذة أن ينطق صوت الحرف بشكل صحيح فقل له "أحسنت"، صوت هذا الحرف " كُ " . أما إذا أخطأ التلميذ/التلميذة فقل له صوت هذا الحرف " كُ " الآن حاول مرة أخرى: انطق لي صوت هذا الحرف ( اطلب من التلميذ/التلميذة تعرف صوت لُ ) . فإذا استطاع التلميذ/التلميذة أن ينطق صوت الحرف بشكل صحيح ، قتل له " أحسنت"، صوت هذا الحرف " لُ " . أما إذا أخطأ التلميذ/التلميذة فقل له صوت هذا الحرف "لُ". هل تفهم ما هو مطلوب منك ؟ عندما أقول لك " ابدأ " أنطق أصوات الأحرف بأفضل طريقة ممكنه سوف التزم الصمت وأستمع لما تقول إلا إذا احتجت مساعدتي، مستعد؟ ابدأ</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'phoneme_blending': {
            'intro': """<p><strong>سأقول كلمة على شكل أجزاء. أريدك أن تجمعها وتخبرني ما هي الكلمة.</strong></p>
<p><strong>بعد أن أقولها، اجمع الأجزاء وقل الكلمة.</strong></p>
<p><strong>هل تفهم ما يجب عليك فعله؟</strong></p>
<p><strong>استمع بعناية، اجمع الأجزاء وقل الكلمة</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'phoneme_segmentation': {
            'intro': """<p><strong>سأقول كلمة. بعد أن أقولها، أخبرني بأصوات الحروف التي تسمعها.</strong></p>
<p><strong>هل تفهم ما يجب عليك فعله؟</strong></p>
<p><strong>ما هي أصوات الحروف التي تسمعها في الكلمة</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'familiar_word': {
            'intro': """<p><strong>إليك بعض الكلمات. أود أن تقرأ لي أكبر عدد ممكن من الكلمات (لا تتهجى الكلمات، بل اقرأها).</strong></p>
<p><strong>إذا لم تستطع قراءة كلمة، تخطها واستمر مع الكلمة التالية. هل تفهم ما يجب عليك فعله؟ عندما أقول "ابدأ"، ابدأ من هنا (أشر إلى الكلمة الأولى) واقرأ الكلمات بأفضل ما يمكنك. أشر إلى كل كلمة أثناء قراءتها. سأبقى صامتاً وأستمع إليك، إلا إذا كنت بحاجة إلى مساعدة. سأخبرك متى تتوقف. مستعد؟ ابدأ.</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'non_word_reading': {
            'intro': """<p><strong>انظر إلى هذه الكلمة، إنها كلمة ليس لها معنى معروف لديك: هذا مثال على ذلك : " لمش "
<br>الآن حاول أنت : اقرأ لي هذه الكلمة " راك " إذا استجاب التلميذ/التلميذة بشكل صحيح، فقل أحسنت ، هذه الكلمة هي " راك" . أما إذا أخطأ التلميذ/التلميذة ، فقل هذه الكلمة هي " راك" .
<br>الآن حاول مرة اخرى : اقرأ لي هذه الكلمة "لمك " إذا استجاب التلميذ/التلميذة بشكل صحيح، فقل أحسنت، هذه الكلمة هي " لمك " . أما إذا أخطأ التلميذ/التلميذة. فقل هذه الكلمة هي " لمك "
<br>هل فهمت المطلوب ؟ هل أنت مستعد ؟ ابدأ .</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'listening_comprehension': {
            'intro': """<p><strong>سأقرأ لك قصة بصوت عالٍ مرتين ثم سأطرح عليك بعض الأسئلة حول القصة. إذا كنت لا تعرف إجابة سؤال، يجب أن تقول ذلك.</strong></p>
<p><strong>يجب أن تستمع بعناية.</strong></p>
<p><strong>هل أنت مستعد؟ سأبدأ.</strong></p>""",
            'questions_intro': '<p><strong>الآن سأطرح عليك بعض الأسئلة حول القصة التي سمعتها للتو.</strong></p>',
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'passage_reading_and_comprehension': {
            'intro': """<p><strong>هذه قصة قصيرة. أريدك أن تقرأها بصوت عالٍ. عندما أقول "ابدأ"، اقرأ القصة بأفضل ما يمكنك. سأبقى صامتاً وأستمع إليك، إلا إذا كنت بحاجة إلى مساعدة. سأطلب منك التوقف بعد دقيقة واحدة.</strong></p>
<p><strong>يمكنك قراءة القصة بصمت لنفسك مرة أخرى. عندما تنتهي، سأطرح عليك بعض الأسئلة حول ما قرأته. هل تفهم ما يجب عليك فعله؟ عندما أقول "ابدأ"، اقرأ القصة. مستعد؟ ابدأ.</strong></p>""",
            'questions_intro': '<p><strong>الآن سأطرح عليك بعض الأسئلة حول القصة التي قرأتها للتو. حاول الإجابة على الأسئلة بأفضل ما يمكنك.</strong></p>',
            'end': '<p><strong>شكراً! لقد أكملت جميع مهام القراءة!</strong></p>'
        },
        'number_identification': {
            'intro': """<p><strong>هذه صفحة مليئة بالأرقام. من فضلك أخبرني باسم كل رقم.</strong></p>
<p><strong>عندما أقول "ابدأ"، ابدأ من هنا وأخبرني بالأرقام. مستعد؟ ابدأ.</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'number_discrimination': {
            'intro': """<p><strong>سأريك أزواجاً من الأرقام. أخبرني أي رقم أكبر.</strong></p>
<p><strong>على سبيل المثال، أيهما أكبر: ٥ أم ٨؟</strong></p>
<p><strong>صحيح! ٨ أكبر من ٥.</strong></p>
<p><strong>الآن لنجرب المزيد.</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'missing_number': {
            'intro': """<p><strong>سأريك بعض أنماط الأرقام مع رقم واحد مفقود.</strong></p>
<p><strong>أخبرني أي رقم مفقود.</strong></p>
<p><strong>على سبيل المثال: ١، ٢، __، ٤. ما هو الرقم المفقود؟</strong></p>
<p><strong>صحيح! ٣ مفقود.</strong></p>
<p><strong>الآن لنجرب المزيد.</strong></p>""",
            'end': '<p><strong>شكراً! لنجرب تمريناً آخر!</strong></p>'
        },
        'addition': {
            'intro': """<p><strong>الآن أريدك أن تحل بعض مسائل الجمع.</strong></p>
<p><strong>سأريك مسائل مثل ٢ + ٣.</strong></p>
<p><strong>أخبرني بالإجابة بأسرع ما يمكن.</strong></p>
<p><strong>مستعد؟ لنبدأ.</strong></p>""",
            'end': '<p><strong>شكراً!</strong></p>'
        },
        'subtraction': {
            'intro': """<p><strong>الآن أريدك أن تحل بعض مسائل الطرح.</strong></p>
<p><strong>سأريك مسائل مثل ٥ - ٢.</strong></p>
<p><strong>أخبرني بالإجابة بأسرع ما يمكن.</strong></p>
<p><strong>مستعد؟ لنبدأ.</strong></p>""",
            'end': '<p><strong>شكراً!</strong></p>'
        },
        'word_problems': {
            'intro': """<p><strong>الآن سأقرأ لك بعض المسائل الكلامية.</strong></p>
<p><strong>استمع بعناية وأخبرني بالإجابة.</strong></p>""",
            'end': '<p><strong>شكراً! لقد أكملت جميع المسائل الكلامية!</strong></p>'
        },
        'observation_checklist': {
            'intro': """<p><strong>قائمة الملاحظة</strong></p>
<p>يرجى تحديد جميع الاستراتيجيات أو السلوكيات التي استخدمها الطالب أثناء التقييم.</p>""",
            'end': '<p><strong>شكراً على إتمام الملاحظة!</strong></p>'
        }
    }
}


# ============================================================================
# FONCTION PRINCIPALE DE GÉNÉRATION
# ============================================================================

def generate_html(structure, language='en'):
    """
    Génère HTML Tangy Form complet depuis structure EGRA/EGMA
    
    Args:
        structure: Structure détectée par analyzer (dict)
        language: Code langue (en, fr, ar, nl)
        
    Returns:
        str: HTML complet Tangy Form
    """
    form_id = f"form-{uuid.uuid4()}"
    lang_instructions = INSTRUCTIONS.get(language, INSTRUCTIONS['en'])
    
    # Configuration Langue et RTL
    lang = language
    is_rtl = (language == 'ar')
    rtl_style = "direction: rtl;" if is_rtl else ""
    rtl_attr = "\n     right-to-left" if is_rtl else ""
    
    # Section instructions générales (toujours en premier)
    general_inst = lang_instructions['general_instructions']
    demo_section = f"""      <tangy-box name="intro_instructions" class="" style="{rtl_style}"><p><em>{general_inst['rapport']}</em></p></tangy-box>
      <tangy-location name="location_pupils" required="" question-number="" label="{general_inst['location_label']}" hint-text="" error-text="" warn-text="" class="" style="{rtl_style}" show-levels="School,Group,Pupil" show-meta-data="" location-src="./assets/locations/location.json">
      </tangy-location>"""
    
    demo_item = FORM_ITEM.format(
        id="item_general_instructions",
        title=general_inst['title'],
        content=demo_section,
        incorrect_threshold="",
        rtl_attr=rtl_attr
    )
    
    # Génération de toutes les tâches
    task_items = []
    for idx, task in enumerate(structure.get('tasks', []), 1):
        task_html = generate_task_html(task, language, lang_instructions, rtl_style, rtl_attr)
        if task_html:
            task_items.append(task_html)
    
    # Assemblage final
    all_items = demo_item + '\n' + '\n'.join(task_items)
    
    html = FORM_WRAPPER.format(
        form_id=form_id,
        title=structure.get('title', 'Assessment Form'),
        items=all_items,
        lang=lang
    )
    
    return html


# ============================================================================
# GÉNÉRATEUR DE TÂCHE UNIFIÉ
# ============================================================================

def generate_task_html(task, language, lang_instructions, rtl_style="", rtl_attr=""):
    """
    Génère HTML pour UNE tâche (dispatcher unifié)
    """
    task_type = task.get('type', 'generic')
    task_id = f"section_{task_type}"
    
    # Récupérer instructions dans la langue appropriée
    if task_type == 'syllable_reading' and task_type not in lang_instructions:
        instructions = lang_instructions.get('letter_knowledge', {})
    elif task_type == 'non_word_reading' and task_type not in lang_instructions:
        instructions = lang_instructions.get('familiar_word', {})
    else:
        instructions = lang_instructions.get(task_type, {})
    
    # Déterminer incorrect-threshold
    threshold = ''
    if task_type in ['phoneme_segmentation', 'phoneme_blending']:
        threshold = '\n     incorrect-threshold="5"'
    
    # Dispatcher
    if task_type in ['letter_knowledge', 'number_identification', 'familiar_word', 'syllable_reading', 'non_word_reading']:
        content = generate_timed_grid(task, instructions, rtl_style)
    
    elif task_type in ['phoneme_blending', 'phoneme_segmentation']:
        content = generate_radio_questions(task, instructions, rtl_style)
    
    elif task_type in ['number_discrimination', 'missing_number']:
        content = generate_radio_questions(task, instructions, rtl_style)
    
    elif task_type in ['addition', 'subtraction']:
        content = generate_radio_questions(task, instructions, rtl_style)
    
    elif task_type == 'word_problems':
        content = generate_word_problems(task, instructions, rtl_style)
    
    elif task_type == 'listening_comprehension':
        content = generate_listening_comprehension(task, instructions, rtl_style)
    
    elif task_type == 'passage_reading_and_comprehension':
        content = generate_passage_reading(task, instructions, rtl_style)
    
    elif task_type == 'observation_checklist':
        content = generate_observation_checklist(task, instructions, rtl_style)
    
    else:
        content = generate_generic(task, instructions)
    
    return FORM_ITEM.format(
        id=task_id,
        title=task.get('title', f'Task {task.get("task_number", "")}'),
        content=content,
        incorrect_threshold=threshold,
        rtl_attr=rtl_attr
    )


# ============================================================================
# GÉNÉRATEURS SPÉCIFIQUES PAR TYPE
# ============================================================================

def generate_timed_grid(task, instructions, rtl_style=""):
    """
    Grille chronométrée
    """
    intro_html = TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'), 
        rtl_style=rtl_style
    )
    
    items = task.get('items', [])
    options = [OPTION.format(value=str(i), text=str(item)) for i, item in enumerate(items, 1)]
    options_html = '\n'.join(options)
    
    grid = TIMED_GRID.format(
        name=task.get('type', 'task'),
        duration=task.get('duration', 60),
        auto_stop=task.get('auto_stop', 10),
        columns=task.get('columns', 5),
        options=options_html,
        rtl_style=rtl_style
    )
    
    end_html = TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'), 
        rtl_style=rtl_style
    )
    
    return intro_html + '\n' + grid + '\n' + end_html


def generate_radio_questions(task, instructions, rtl_style=""):
    """
    Questions avec radio buttons
    """
    sections = []
    
    sections.append(TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'), 
        rtl_style=rtl_style
    ))
    
    items = task.get('items', [])
    
    for i, item in enumerate(items, 1):
        label = format_item_label(task['type'], item)
        
        # ✅ CORRECTION: Ajout de rtl_style=rtl_style
        radio = RADIO_BUTTONS.format(
            name=f"{task['type']}{i}",
            question_number=str(i),
            label=label,
            hint_text="",
            rtl_style=rtl_style 
        )
        sections.append(radio)
    
    sections.append(TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'), 
        rtl_style=rtl_style
    ))
    
    return '\n'.join(sections)


def format_item_label(task_type, item):
    """Formate le label selon le type de tâche"""
    
    if task_type == 'number_discrimination':
        if isinstance(item, list) and len(item) >= 2:
            return f"Which is bigger: {item[0]} or {item[1]}?"
        return str(item)
    
    elif task_type == 'missing_number':
        if isinstance(item, list) and len(item) >= 4:
            return f"{item[0]}, {item[1]}, __, {item[3]}"
        return str(item)
    
    else:
        return str(item)


def generate_word_problems(task, instructions, rtl_style=""):
    """
    Problèmes écrits
    """
    sections = []
    
    sections.append(TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'), 
        rtl_style=rtl_style
    ))
    
    items = task.get('items', [])
    
    for i, problem_text in enumerate(items, 1):
        problem_box = TANGY_BOX.format(
            name=f"word_problem_{i}_text",
            content=f"<p><strong>Problem {i}:</strong></p><p>{problem_text}</p>", 
            rtl_style=rtl_style
        )
        sections.append(problem_box)
        
        # ✅ CORRECTION: Ajout de rtl_style=rtl_style
        radio = RADIO_BUTTONS.format(
            name=f"word_problem{i}",
            question_number=str(i),
            label=f"Student's answer to problem {i}",
            hint_text="",
            rtl_style=rtl_style
        )
        sections.append(radio)
    
    sections.append(TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'), 
        rtl_style=rtl_style
    ))
    
    return '\n'.join(sections)


def generate_listening_comprehension(task, instructions, rtl_style=""):
    """
    Listening comprehension
    """
    sections = []
    
    intro_content = instructions.get('intro', '<p>Instructions</p>')
    passage = task.get('passage', '')
    if passage:
        intro_content += f"\n<p><strong>{passage}</strong></p>"
    
    intro_content += f"\n{instructions.get('questions_intro', '<p>Questions:</p>')}"
    
    sections.append(TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=intro_content, 
        rtl_style=rtl_style
    ))
    
    items = task.get('items', [])
    
    for i, question in enumerate(items, 1):
        # ✅ DÉJÀ PRÉSENT MAIS VÉRIFIÉ
        radio = RADIO_BUTTONS.format(
            name=f"listening_comp{i}",
            question_number=str(i),
            label=str(question),
            hint_text="",
            rtl_style=rtl_style
        )
        sections.append(radio)
    
    sections.append(TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'), 
        rtl_style=rtl_style
    ))
    
    return '\n'.join(sections)


def generate_passage_reading(task, instructions, rtl_style=""):
    """
    Passage reading and comprehension
    """
    sections = []
    
    sections.append(TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Instructions</p>'), 
        rtl_style=rtl_style
    ))
    
    # Passage comme grille timed
    items = task.get('items', [])
    options = [OPTION.format(value=str(i), text=str(word)) for i, word in enumerate(items, 1)]
    options_html = '\n'.join(options)
    
    grid = TIMED_GRID.format(
        name=task.get('type', 'passage_reading'),
        duration=task.get('duration', 60),
        auto_stop=task.get('auto_stop', 5),
        columns=task.get('columns', 5),
        options=options_html,
        rtl_style=rtl_style
    )
    sections.append(grid)
    
    # Questions de compréhension
    comprehension_items = task.get('comprehension_items', [])
    if comprehension_items:
        comp_intro = TANGY_BOX.format(
            name="intro_passage_comprehension",
            content=instructions.get('questions_intro', '<p>Questions:</p>'), 
            rtl_style=rtl_style
        )
        sections.append(comp_intro)
        
        for i, question in enumerate(comprehension_items, 1):
            # ✅ CORRECTION MAJEURE: Ajout de rtl_style=rtl_style
            radio = RADIO_BUTTONS.format(
                name=f"passage_comp{i}",
                question_number=str(i),
                label=str(question),
                hint_text="",
                rtl_style=rtl_style
            )
            sections.append(radio)
    
    sections.append(TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'), 
        rtl_style=rtl_style
    ))
    
    return '\n'.join(sections)


def generate_observation_checklist(task, instructions, rtl_style=""):
    """
    Observation checklist
    """
    sections = []
    
    sections.append(TANGY_BOX.format(
        name=f"intro_{task['type']}",
        content=instructions.get('intro', '<p>Observation Checklist</p>'), 
        rtl_style=rtl_style
    ))
    
    items = task.get('items', [])
    checkbox_options = [CHECKBOX_OPTION.format(value=str(i), text=str(item)) for i, item in enumerate(items, 1)]
    checkbox_html = '\n'.join(checkbox_options)
    
    checklist = CHECKBOX_GROUP.format(
        name='observation_checklist',
        label='Check all that apply:',
        options=checkbox_html, 
        rtl_style=rtl_style
    )
    sections.append(checklist)
    
    sections.append(TANGY_BOX.format(
        name=f"end_{task['type']}",
        content=instructions.get('end', '<p>Thank you!</p>'), 
        rtl_style=rtl_style
    ))
    
    return '\n'.join(sections)


def generate_generic(task, instructions):
    """Fallback pour types non reconnus"""
    # Note: INPUT_TEXT pourrait aussi nécessiter rtl_style si modifié dans templates.py
    # Pour l'instant on garde tel quel car INPUT_TEXT n'a pas {rtl_style} dans le template standard fourni
    return INPUT_TEXT.format(
        name=task.get('type', 'task'),
        label=task.get('title', 'Input'),
        rtl_style=""
    )


# ============================================================================
# VALIDATION HTML
# ============================================================================

def validate_html(html):
    """
    Valide conformité HTML généré
    """
    errors = []
    
    if '<tangy-form id=' not in html:
        errors.append("Missing <tangy-form> wrapper")
    
    if '<tangy-form-item' not in html:
        errors.append("Missing <tangy-form-item>")
    
    if '<template>' not in html:
        errors.append("Missing <template> tags")
    
    if 'correct="1"' in html or 'correct="true"' in html:
        errors.append('Incorrect attribute format: use correct="" not correct="1"')
    
    return (len(errors) == 0, errors)