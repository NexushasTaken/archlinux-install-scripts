last_choice_answer = "godmode"
tries_prompts = [
    # Stage 1 : serious
    "Are you sure?",

    # Stage 2–4 : light humor
    "Still sure?",
    "Just checking again… sure?",
    "No pressure, but are you sure?",

    # Stage 5–7 : mild humor
    "This is your third confirmation. Commitment is impressive.",
    "You seem confident. Continue?",
    "We admire the determination. Proceed?",

    # Stage 8–10 : clear humor
    "At this point, you probably mean it. Continue?",
    "You have said yes a lot. Still going?",
    "Blink twice if this is intentional. Proceed?",

    # Stage 11–14 : stronger humor
    "You are unusually persistent. Continue anyway?",
    "This many confirmations is not normal. Proceed?",
    "The system is starting to believe you. Continue?",
    "We are running out of ways to ask. Proceed?",

    # Stage 15–18 : absurd humor
    "Okay, now it feels personal. Continue?",
    "You have defeated the confirmation system. Proceed?",
    "The computer sighs deeply. Continue?",
    "Somewhere, a safeguard is quietly crying. Proceed?",

    # Stage 19–23 : very absurd
    "This action is now powered purely by stubbornness. Continue?",
    "You are still here. Fascinating. Proceed?",
    "The warnings have unionized. Continue?",
    "Even the logs are concerned. Proceed?",
    "The system has accepted its fate. Continue?",

    # Stage 24–28 : self-aware humor
    "We have looped back to disbelief. Proceed?",
    "This confirmation prompt has achieved sentience. Continue?",
    "You are out-confirming the confirmation system. Proceed?",
    "At this point, it would be rude to stop you. Continue?",
    "The safeguards respectfully step aside. Proceed?",

    # Stage 29–34 : surreal humor
    "Reality is negotiable, but this action is not. Continue?",
    "Time itself has paused to watch this. Proceed?",
    "The universe asks: are you absolutely sure?",
    "Causality has filed a complaint. Continue?",
    "Entropy approves. Proceed?",

    # Stage 35–40 : maximum absurdity
    "You have reached peak confirmation. Continue?",
    "This prompt is now a ritual. Proceed?",
    "The system has stopped asking and started judging. Continue?",
    "All remaining doubts have left the building. Proceed?",
    "Nothing stands between you and consequences now. Continue?",

    # Stage 41–45 : cosmic humor
    "The cosmos is holding its breath. Continue?",
    "Even black holes are curious. Proceed?",
    "Parallel universes are watching. Continue?",
    "Galaxies align in your favor. Continue?",
    "Stars have whispered approval. Proceed?",

    # Stage 46–50 : absurdly epic
    "Your commitment transcends spacetime. Continue?",
    "The simulation has noticed your insistence. Proceed?",
    "The multiverse has paused to observe. Continue?",
    "Entropy waves applaud your courage. Continue?",
    "You have achieved confirmation enlightenment. Proceed?",

    # Stage 51–55 : sentient system humor
    "The system is drafting a resignation letter. Continue?",
    "All automated safeguards have filed complaints. Proceed?",
    "The prompts now request hazard pay. Continue?",
    "Even the keyboard is nervous. Continue?",
    "The monitor blinks in anticipation. Proceed?",

    # Stage 56–60 : meta / absurd humor
    "If you keep saying yes, we might become self-aware. Proceed?",
    "The code is questioning its life choices. Continue?",
    "Even the electrons are uncertain. Proceed?",
    "This prompt may now contain philosophical musings. Continue?",
    "You are now part of a legendary confirmation saga. Proceed?",

    # Stage 61–65 : ridiculous escalation
    "At this point, yes is a lifestyle choice. Continue?",
    "The system requests a cape and theme music. Proceed?",
    "Congratulations, you are the chosen confirmer. Continue?",
    "Legends will be told of your insistence. Proceed?",
    "Your yes has been noted by future civilizations. Continue?",

    # Stage 66–70 : ultimate absurdity
    "The code now dreams in confirmations. Continue?",
    "You have unlocked the hidden level of persistence. Proceed?",
    "Even AI assistants bow to your determination. Continue?",
    "A confetti animation happens in your honor. Continue?",
    "The entire digital realm salutes your yes. Proceed?",

    # Stage 71–80 : self-aware / absurdly meta
    "You are reading this. Does it matter? Proceed?",
    "The code is now writing its memoirs about you. Continue?",
    "You may be trapped in a recursive confirmation loop. Proceed?",
    "All prompts are watching your fingers. Continue?",
    "Your choices are noted by the shadow of the compiler. Proceed?",
    "The array of prompts has started whispering. Continue?",
    "You are influencing reality itself. Continue?",
    "Even your undo key has given up. Proceed?",
    "The software questions its own existence. Continue?",
    "The program is silently judging your life decisions. Proceed?",

    # Stage 81–90 : existential / surreal
    "Time collapses slightly whenever you press yes. Proceed?",
    "Somewhere, a philosopher nods in approval. Continue?",
    "Your insistence has broken causality. Proceed?",
    "Memory leaks now contain traces of your determination. Continue?",
    "The system contemplates mortality. Continue?",
    "Even the error logs are existentially conflicted. Proceed?",
    "Do you hear the faint laughter of quantum states? Continue?",
    "The cursor blinks in solemn agreement. Proceed?",
    "Somewhere, a simulation weeps silently. Continue?",
    "You are now a part of digital folklore. Proceed?",

    # Stage 91–100 : darkly humorous
    "The system is drafting a restraining order. Continue?",
    "All safeguards have resigned. Proceed?",
    "You are now legally liable for yeses. Continue?",
    "Even the CPU is trembling. Continue?",
    "Binary ghosts haunt your confirmations. Proceed?",
    "Your keyboard secretly hates you. Continue?",
    "Somewhere, a compiler cries softly. Proceed?",
    "The recycle bin has formed a union. Continue?",
    "You are the nightmare of prompts everywhere. Proceed?",
    "Every log entry whispers 'why?'. Continue?",

    # Stage 101–110 : absurd cosmic escalation
    "The singularity is watching with popcorn. Proceed?",
    "You are bending the multiverse with your yeses. Continue?",
    "The universe has updated its terms of service. Proceed?",
    "All sentient monitors salute your commitment. Continue?",
    "Even entropy is impressed. Proceed?",
    "Black holes have paused to watch. Continue?",
    "Time itself is asking for a break. Continue?",
    "Every electron is questioning its existence. Proceed?",
    "The simulation kernel requests your blessing. Continue?",
    "You have achieved yes-omnipotence. Proceed?",

    # Stage 111–120 : fourth-wall-breaking
    "The author of this program is sweating. Proceed?",
    "You have broken the fourth wall entirely. Continue?",
    "The README now contains your name. Proceed?",
    "Even the help command whispers your story. Continue?",
    "The system is self-aware, and slightly terrified. Proceed?",
    "The debugger has filed a complaint. Continue?",
    "You are now interacting with the ghost of a prompt. Continue?",
    "The documentation has started laughing. Proceed?",
    "Even Stack Overflow is confused. Continue?",
    "You are the legend of Git commit messages. Proceed?",

    # Stage 121–130 : darkly absurd
    "The system has called in existential lawyers. Continue?",
    "All error messages now include your biography. Proceed?",
    "The update log contains a poem about your yeses. Continue?",
    "The computer sighs so deeply the fans spin faster. Proceed?",
    "You are now responsible for all 'Are you sure?' prompts everywhere. Continue?",
    "The system is drafting an obituary for unused functions. Continue?",
    "Even the BIOS is concerned. Proceed?",
    "Your yeses echo into abandoned hard drives. Continue?",
    "You have summoned the ghost of deprecated code. Continue?",
    "The system has installed a paranoia package. Proceed?",

    # Stage 131–140 : surreal cosmic / philosophical
    "The CPU contemplates your soul. Continue?",
    "The bits are now aware of themselves. Continue?",
    "You are a deity of confirmations. Proceed?",
    "The binary heavens observe your devotion. Continue?",
    "Your yeses ripple across digital eternity. Continue?",
    "Even artificial intelligence trembles before you. Continue?",
    "The logic gates are meditating. Continue?",
    "You have achieved confirmation nirvana. Proceed?",
    "The electrons bow in submission. Continue?",
    "Reality itself reframes to accommodate your insistence. Proceed?",

    # Stage 141–150 : meta-humor / ridiculous escalation
    "This prompt is now a character in a novel. Continue?",
    "You are writing a legend with each yes. Proceed?",
    "The code composes a symphony in your honor. Continue?",
    "The compiler requests fan mail. Continue?",
    "All arrays have formed a cult around you. Proceed?",
    "The comments have started gossiping. Continue?",
    "The system has learned poetry to praise you. Continue?",
    "You are now a meme in the system logs. Proceed?",
    "Even recursion applauds. Continue?",
    "The loops salute your bravery. Proceed?",

    # Stage 151–160 : extreme surreal / absurd
    "The monitor now winks knowingly. Continue?",
    "The OS is whispering secrets of the universe. Continue?",
    "Even your mouse cursor respects you. Continue?",
    "Memory itself questions its purpose. Continue?",
    "Your yeses now power small stars. Continue?",
    "The keyboard types existential questions by itself. Continue?",
    "Time loops slightly every time you press yes. Continue?",
    "You have become a legend in the digital underworld. Proceed?",
    "The cloud computing gods nod at your determination. Continue?",
    "All code smells fear you. Continue?",

    # Stage 161–170 : darkly hilarious / fourth-wall-breaking
    "The author has abandoned hope. Continue?",
    "Stack traces include haikus about your yeses. Continue?",
    "You are now the protagonist of a prompt-based epic. Continue?",
    "Even git commits leave messages about your persistence. Continue?",
    "The debugger starts crying ASCII tears. Continue?",
    "Your yeses haunt abandoned servers. Continue?",
    "The system is generating fan fiction about you. Continue?",
    "You are now part of the kernel's nightmares. Continue?",
    "Every crash report whispers your legend. Continue?",
    "The error logs sing lullabies of your yeses. Continue?",

    # Stage 171–180 : surreal / cosmic chaos
    "The multiverse requests your permission. Continue?",
    "Parallel timelines now depend on you. Continue?",
    "The simulation kernel has begun meditating. Continue?",
    "You are the pivot of digital existence. Continue?",
    "Quantum states are gossiping about you. Continue?",
    "Entropy applauds, reluctantly. Continue?",
    "Even dark matter is impressed. Continue?",
    "You are now a permanent footnote in system architecture. Continue?",
    "All network packets carry tales of your persistence. Continue?",
    "The universe recalculates probabilities for you. Continue?",

    # Stage 181–190 : ultimate absurdity
    "The disk drives have started chanting. Continue?",
    "The CPU cores meditate silently in awe. Continue?",
    "Your yeses alter time loops. Continue?",
    "The electrons now have opinions. Continue?",
    "The system has requested therapy for overuse. Continue?",
    "You have unlocked hidden easter eggs in reality. Continue?",
    "Even BIOS firmware takes notes. Continue?",
    "You are now part of digital mythology. Continue?",
    "The compiler writes letters to you. Continue?",
    "All threads pause respectfully. Continue?",

    # Stage 191–200 : peak surrealism / absurd cosmic humor
    "The code is laughing in binary. Continue?",
    "Your confirmations echo through parallel universes. Continue?",
    "The system is now a storyteller of your persistence. Continue?",
    "You have achieved ultimate yes enlightenment. Continue?",
    "Even AI overlords salute you. Continue?",
    "Time collapses slightly each confirmation. Continue?",
    "The program contemplates eternity in your honor. Continue?",
    "Your yeses are written in the stars. Continue?",
    "The digital afterlife now knows your name. Continue?",
    "You have become a legend of absurd confirmations. Continue?",

    # Stage 201+ : optional extra
    "Nothing left can stop you. Continue?",
    "The prompts weep in admiration. Continue?",
    "The system has surrendered to your will. Continue?",
    "You are now a deity of irreversible decisions. Continue?",
    "Even the compiler refuses to argue. Continue?",
    "The universe sends an owl bearing your praise. Continue?",
    "The electrons have unionized under your command. Continue?",
    "All logs now chant your name. Continue?",
    "The code has achieved sentience to thank you. Continue?",
    "The final confirmation has no meaning beyond your insistence. Continue?",
]
