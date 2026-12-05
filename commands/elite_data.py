"""Misiones elites del bot."""

ELITE_MISSIONS = {
    "fire_birds": {
        "title": "Call of the Firebirds",
        "job": "summoner",
        "level": 35,
        "description": (
            "A pair of vampires is surrounding a safe house used by  "
            "revolutionaries, you must defeat both threats "
            "to prevent innocent people from being hurt."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Invoke your birds",
                "emoji": "🔥",
                "success_chance": 0.80,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "The birds helped you to wipe out the vampires. "
                    "The place is safe, for now."
                ),
                "failure_text": (
                    "You lost your control out of rage, "
                    "the fire caught supplies, and now "
                    "your heart carries the burden of guilt."
                ),
            },
            "choice_two": {
                "label": "Invoke your turtle as a shield",
                "emoji": "🐢",
                "success_chance": 0.70,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "Everyone escaped thanks to the turtle's barrier, "
                    "they're all safe and gratufl with you. "
                    "But safety is not "
                    "guaranteed, they might come back soon."
                ),
                "failure_text": (
                    "One of the vampires broke the turtle's shield, "
                    "you barely managed to escape, with some bruises."
                ),
            },
        },
    },
    "astral_portal": {
        "title": "The Astral Portal",
        "job": "summoner",
        "level": 35,
        "description": (
            "Your emotions get more complicated everyday "
            "grief and rage holds into your heart, "
            "your beloved ones offer their help. "
            "You managed to invoke an untamed creature."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Force it",
                "emoji": "🌑",
                "success_chance": 0.80,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "Seems to work, still the creature seems "
                    "a bit too aggresive than the others. Now you "
                    "have a wild one under your domain."
                ),
                "failure_text": (
                    "You cannot force yourself now; "
                    "it was a risky thing to do, you had to close "
                    "the portal and rest a lot after that."
                ),
            },
            "choice_two": {
                "label": "Breath through it",
                "emoji": "💜",
                "success_chance": 0.70,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "With enough support, you managed to tame "
                    "your little creation. Your heart fills "
                    "with relief, but some sadness remains in there."
                ),
                "failure_text": (
                    "You can't take it anymore. It hurts to try. "
                    "you force your creature back to hell."
                ),
            },
        },
    },
    "spirit_dragon": {
        "title": "The Spirit Dragon",
        "job": "summoner",
        "level": 35,
        "description": (
            "A vampire from the upper class is blocking "
            "the main bridge to Machecoul, threatening to "
            "harm innocent people."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Unleash your dragon",
                "emoji": "🐉",
                "success_chance": 0.80,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "You and your companion defeat the vampire with "
                    "enough dedication. You're a good person, they "
                    "thanked you with a warm meal."
                ),
                "failure_text": (
                    "The dragon's power leaves you weak, an advantage to "
                    "the wounded vampire, who disappears back into the woods "
                    "Still, people thanked your courage."
                ),
            },
            "choice_two": {
                "label": "Rapid attacks with lesser spirits",
                "emoji": "✨",
                "success_chance": 0.70,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "You surround him with your summons until you have him "
                    "cornered, and manage to defeat him without using up "
                    "all your energy. Good job."
                ),
                "failure_text": (
                    "The vampire catched one of your dear birds, "
                    "breaks the link, and you take the blow yourself."
                ),
            },
        },
    },
    "ancestors_whispers": {
        "title": "The Whispers of the Ancestors",
        "job": "summoner",
        "level": 35,
        "description": (
            "In the middle of the night, the voices "
            "of your ancestors echo in your head. Asking you to recover "
            "an ancient stolen relic that is in a mansion."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Manipulate the metal in the railings",
                "emoji": "⛓️",
                "success_chance": 0.80,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "The iron obeys your will, you disarm the guards in "
                    "silence and retrieve the relic from a hidden "
                    "chest, some louis d'or remain there, along with"
                    "the relic. Lucky you."
                ),
                "failure_text": (
                    "Your technique is sloppy, you lost the track "
                    "of time. The guards almost caught you, you barely "
                    "managed to escape."
                ),
            },
            "choice_two": {
                "label": "Ask for a hidden shortcut",
                "emoji": "🕯️",
                "success_chance": 0.70,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "Your ancestors guide you through the place and "
                    "into a secret shortcut. You made no noise, the "
                    "chest is yours. Not a single drop of blood tonight."
                ),
                "failure_text": (
                    "You're not strong enough to communicate with them"
                    "you decide to go back to your shelter. "
                    "You lost the opportunity, for now"
                ),
            },
        },
    },
    "crossroads_ritual": {
        "title": "The Crossroads Ritual",
        "job": "summoner",
        "level": 35,
        "description": (
            "The soul of a fallen ally is trapped between the world "
            "of the living and the afterlife.\n"
            "You must perform a ritual at a crossroads at midnight "
            "to guide the soul back."
        ),
        "question": "How will you guide the soul back?",
        "choices": {
            "choice_one": {
                "label": "Draw a sacred symbol and offer tribute",
                "emoji": "🕯️",
                "success_chance": 0.80,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "The spirits accept your offering. You cross the "
                    "spiritual veil and free the trapped soul. "
                    "Your efforts are rewarded."
                ),
                "failure_text": (
                    "A shadow slips through the portal, disrupting "
                    "communication and breaking your concentration. "
                    "The portal closes, leaving you dazed."
                ),
            },
            "choice_two": {
                "label": "Forge a magical iron anchor",
                "emoji": "⚓",
                "success_chance": 0.70,
                "success_pay": (1, 3),
                "failure_pay": (0, 0),
                "success_text": (
                    "The metal channels the ancestral power of your "
                    "hands like a beacon. The soul returns intact "
                    "and relieved."
                ),
                "failure_text": (
                    "The magical tension causes the iron to explode. "
                    "The ritual fails, and the blast leaves you dazed."
                ),
            },
        },
    },
    "defiant_lieut": {
        "title": "The Defiant Lieutenant",
        "job": "lieutenant",
        "level": 50,
        "description": (
            "One of your own is beginning to question the Vampire "
            "Messiah's authority, pulling strings from the shadows "
            "and behaving suspiciously. You'd swear he's a traitor."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Confront",
                "emoji": "🗡️",
                "success_chance": 0.80,
                "success_pay": (2, 4),
                "failure_pay": (0, 0),
                "success_text": (
                    "You execute the traitor in a duel, "
                    "take his place and receive your reward. "
                    "Your loyalty is unshakeable."
                ),
                "failure_text": (
                    "The lieutenant seems to be stronger and older "
                    "than you. He humiliates you and makes you pay "
                    "dearly to spare your life. Your ego is in "
                    "tatters."
                ),
            },
            "choice_two": {
                "label": "Ally",
                "emoji": "🖤",
                "success_chance": 0.70,
                "success_pay": (4, 8),
                "failure_pay": (0, 0),
                "success_text": (
                    "His secrets intrigue you. You decide to join "
                    "him in his investigation whilst remaining "
                    "part of Erzsebet's faction. Congratulations, "
                    "you've gained an ally."
                ),
                "failure_text": (
                    "Drolta tracks your movements. You don't want "
                    "to know what happens next. There'll be nothing "
                    "left of you."
                ),
            },
        },
    },
    "crimson_banquet": {
        "title": "The Crimson Banquet",
        "job": "lieutenant",
        "level": 50,
        "description": (
            "The court is holding a private feast with "
            "several of your kind allied to your Goddess, "
            "and they task you with 'supplying' the "
            "banquet, by capturing people from the slums and "
            "nearby villages without attracting attention."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Quick night-time raid",
                "emoji": "🦇",
                "success_chance": 0.80,
                "success_pay": (2, 4),
                "failure_pay": (0, 0),
                "success_text": (
                    "You load up the cart quietly before "
                    "a row breaks out. You've been "
                    "rewarded"
                ),
                "failure_text": (
                    "Te village was being protected and kept "
                    "under surveillance; it seems you won't "
                    "be able to get any supplies tonight. "
                    "You fled before they could hurt you."
                ),
            },
            "choice_two": {
                "label": "False promises",
                "emoji": "🎭",
                "success_chance": 0.70,
                "success_pay": (4, 8),
                "failure_pay": (0, 0),
                "success_text": (
                    "You deceived people with food and "
                    "sustenance, a cruel way to carry out your "
                    "task. You haven't wasted any of your "
                    "precious energy."
                ),
                "failure_text": (
                    "The crack of the whip brings you to"
                    "halt in an instant. A hunter hasn't taken "
                    "kindly to your little game. You make your "
                    "escape, badly injured, hoping he won't "
                    "find you any time sooner."
                ),
            },
        },
    },
    "eclipse_ritual": {
        "title": "The Eclipse Ritual",
        "job": "lieutenant",
        "level": 50,
        "description": (
            "The sky begins to darken as Erzsebet "
            "channels Sekhmet's power to devour "
            "the sun, you must defend the perimeter of "
            "the altar against any invader."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Defend the entrance",
                "emoji": "🛡️",
                "success_chance": 0.80,
                "success_pay": (2, 4),
                "failure_pay": (0, 0),
                "success_text": (
                    "You defend the entrance to the Palace right "
                    "to the very end. You keep anyone who tries "
                    "to interrupt your Goddess at bay."
                ),
                "failure_text": (
                    "You failed to defend the entrance. You are not"
                    "strong enough for this. You should've stay "
                    "inside."
                ),
            },
            "choice_two": {
                "label": "Lurk from the shadows",
                "emoji": "🌑",
                "success_chance": 0.70,
                "success_pay": (4, 8),
                "failure_pay": (0, 0),
                "success_text": (
                    "You thwart anyone who tries to disrupt the "
                    "ritual. You ensure the situal's success "
                    "without a scratch"
                ),
                "failure_text": (
                    "Your enemies are closing in on you, "
                    "intent on killing you. You must escape quickly "
                    "and return to the safety"
                ),
            },
        },
    },
    "messiah_decree": {
        "title": "The Messiah's Decree",
        "job": "lieutenant",
        "level": 50,
        "description": (
            "You have received direct orders from "
            "your superiors to crush a cell of revolutionary "
            "rebels in Paris. You want to prove the loyalty "
            "whose mark you bear on your forehead, so you "
            "venture deep into the forest."
        ),
        "question": "What will you do?",
        "choices": {
            "choice_one": {
                "label": "Lead a massacre",
                "emoji": "⚔️",
                "success_chance": 0.80,
                "success_pay": (2, 4),
                "failure_pay": (0, 0),
                "success_text": (
                    "You've swiftly crushed the revolutionaries; "
                    "news of your success spreadfar and wide among your kind "
                    "and you proudly display it. You have been rewarded, "
                    "lucky."
                ),
                "failure_text": (
                    "Your strategy is rubbish; all the commotion "
                    "and chaos is attracting a vampire hunter. "
                    "You're injured, and luckt that you're alive."
                ),
            },
            "choice_two": {
                "label": "Infiltrate",
                "emoji": "🎭",
                "success_chance": 0.70,
                "success_pay": (4, 8),
                "failure_pay": (0, 0),
                "success_text": (
                    "Your silence is your strenght. You've "
                    "taken out the group's leaders, aroused no "
                    "suspicion whatsoever, and received your reward."
                ),
                "failure_text": (
                    "You thought strategy would be enough "
                    "but it wasn't. They've set you a trap with crosses and "
                    "silver; "
                    "you're injured and you've achieved nothing at all."
                ),
            },
        },
    },
    "scarlet_relic": {
        "title": "The Scarlet Relic",
        "job": "lieutenant",
        "level": 50,
        "description": (
            "An ancient chalice stained with the blood of Sekhmet "
            "lies hidden beneath an abandoned sanctuary. Drolta "
            "orders you to retrieve it for Erzsebet. Yet something "
            "within the sanctuary refuses to surrender the relic."
        ),
        "question": "How will you retrieve the chalice?",
        "choices": {
            "choice_one": {
                "label": "Break the sacred seal",
                "emoji": "⛓️",
                "success_chance": 0.80,
                "success_pay": (2, 4),
                "failure_pay": (0, 0),
                "success_text": (
                    "The seal shatters beneath your power. You return "
                    "with the chalice intact, earning Drolta's approval. "
                    "Your devotion has not gone unnoticed."
                ),
                "failure_text": (
                    "The seal releases a blinding light. You retreat "
                    "empty-handed, with burns and a wounded pride. "
                    "Drolta will not be pleased."
                ),
            },
            "choice_two": {
                "label": "Decipher ancient inscriptions",
                "emoji": "📜",
                "success_chance": 0.70,
                "success_pay": (4, 8),
                "failure_pay": (0, 0),
                "success_text": (
                    "You decipher the ancient inscriptions and undo "
                    "the seal without disturbing the divine blood. "
                    "Drolta is pleased with your discovery. "
                    "You've earned your Goddess's favour."
                ),
                "failure_text": (
                    "You misinterpret the inscriptions and disturb "
                    "the relic. Divine energy begins to seep through "
                    "the seal, burning your skin. You flee before "
                    "the flames consume you entirely."
                ),
            },
        },
    },
}
