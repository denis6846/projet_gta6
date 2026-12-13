// Chat d'un salon.
// Toutes les 2 secondes, on demande au serveur les derniers messages (en JSON)
// et on les affiche : la page n'a jamais besoin d'être rechargée.

var urlMessages = $('#chat').data('messages-url');
var urlEnvoyer = $('#chat').data('post-url');
var urlSupprimer = $('#chat').data('delete-url');   // contient « /0/ », remplacé par l'id du message
var urlSignaler = $('#chat').data('report-url');
var estConnecte = $('#chat').data('logged-in') === 'oui';
// Jeton CSRF : Django refuse les requêtes POST qui ne l'ont pas
var jetonCsrf = $('input[name=csrfmiddlewaretoken]').val();

var dernierJson = '';  // pour ne redessiner la liste que si elle a changé
var ordre = 'anciens'; // ordre d'affichage : 'anciens' (plus anciens d'abord) ou 'recents'


// ---------- Afficher les messages

// Crée l'élément HTML d'un message.
// On utilise .text() pour le contenu : si quelqu'un écrit du HTML, il est affiché tel quel, pas exécuté.
function creerMessage(message) {
    var li = $('<li class="msg"></li>');
    if (message.is_mine) {
        li.addClass('msg-moi');
    }

    // Photo de profil, ou les initiales s'il n'y a pas de photo
    if (message.avatar) {
        li.append($('<img class="avatar" alt="">').attr('src', message.avatar));
    } else {
        li.append($('<span class="avatar initiales"></span>').text(message.initials));
    }

    var corps = $('<div class="msg-corps"></div>');
    var entete = $('<p></p>');
    entete.append($('<a class="msg-auteur"></a>').attr('href', message.author_url).text(message.author));
    if (message.role !== 'Membre') {
        entete.append(' ', $('<span class="msg-role"></span>').text(message.role));
    }
    entete.append(' ', $('<span class="msg-heure"></span>').text(message.time));
    corps.append(entete);
    corps.append($('<p class="msg-texte"></p>').text(message.content));

    // Boutons Supprimer / Signaler (l'id du message est rangé dans data-id)
    if (message.can_delete) {
        corps.append($('<button type="button" class="supprimer">Supprimer</button>').attr('data-id', message.id));
    }
    if (estConnecte && !message.is_mine) {
        corps.append($('<button type="button" class="signaler">Signaler</button>').attr('data-id', message.id));
    }

    li.append(corps);
    return li;
}

function chargerMessages() {
    $.getJSON(urlMessages, function (data) {
        $('#chat-status').text('');
        // Affiche ou cache « (verrouillé) » si un modérateur a changé l'état du salon
        if (data.locked) {
            $('#lock-badge').removeClass('cache');
        } else {
            $('#lock-badge').addClass('cache');
        }

        // Si rien n'a changé depuis la dernière fois, on ne touche à rien
        var json = JSON.stringify(data.messages);
        if (json === dernierJson) {
            return;
        }
        dernierJson = json;

        var liste = $('#chat-log');
        // Était-on tout en bas de la liste ? (sinon l'utilisateur lit d'anciens messages)
        var etaitEnBas = liste[0].scrollHeight - liste.scrollTop() - liste.innerHeight() < 80;

        // Tri des messages par date, comme le tri du TP3
        data.messages.sort(function (a, b) {
            var resultat = new Date(a.date) - new Date(b.date);  // négatif si a est plus ancien
            if (ordre === 'recents') {
                return -resultat;
            }
            return resultat;
        });

        liste.empty();
        if (data.messages.length === 0) {
            liste.append('<li>Aucun message pour le moment. Lance la discussion !</li>');
        }
        for (const message of data.messages) {
            liste.append(creerMessage(message));
        }

        // Plus anciens d'abord : le dernier message est en bas, on descend
        if (ordre === 'anciens' && etaitEnBas) {
            liste.scrollTop(liste[0].scrollHeight);
        }
    }).fail(function () {
        $('#chat-status').text('Connexion perdue, nouvelle tentative...');
    });
}


// ---------- Envoyer, supprimer, signaler

// Affiche le message d'erreur renvoyé par le serveur (ex : « Tu es en sourdine. »)
function afficherErreur(reponse) {
    if (reponse.responseJSON && reponse.responseJSON.error) {
        $('#chat-status').text(reponse.responseJSON.error);
    } else {
        $('#chat-status').text('Erreur, réessaie.');
    }
}

function envoyerMessage() {
    var texte = $('#chat-input').val().trim();
    if (texte === '') {
        return;
    }
    $.post(urlEnvoyer, {content: texte, csrfmiddlewaretoken: jetonCsrf})
        .done(function () {
            $('#chat-input').val('');
            mettreAJourCompteur();
            chargerMessages();
        })
        .fail(afficherErreur);
}

function supprimerMessage(id) {
    if (!confirm('Supprimer ce message ?')) {
        return;
    }
    $.post(urlSupprimer.replace('/0/', '/' + id + '/'), {csrfmiddlewaretoken: jetonCsrf})
        .done(chargerMessages)
        .fail(afficherErreur);
}

function signalerMessage(id) {
    var raison = prompt('Pourquoi signaler ce message ?');
    if (raison === null) {
        return;  // l'utilisateur a cliqué sur Annuler
    }
    $.post(urlSignaler.replace('/0/', '/' + id + '/'), {reason: raison, csrfmiddlewaretoken: jetonCsrf})
        .done(function () {
            $('#chat-status').text('Merci, les modérateurs vont regarder.');
        })
        .fail(afficherErreur);
}


// ---------- Tri des messages et compteur de caractères

function changerOrdre(nouvelOrdre, bouton) {
    ordre = nouvelOrdre;
    $('#tri-messages button').removeClass('choisi');
    $(bouton).addClass('choisi');
    dernierJson = '';   // force le réaffichage de la liste dans le nouvel ordre
    chargerMessages();
    if (ordre === 'recents') {
        $('#chat-log').scrollTop(0);  // les plus récents sont en haut
    }
}

function mettreAJourCompteur() {
    var nb = $('#chat-input').val().length;
    $('#compteur').text(nb + ' / 1000 caractères');
    // En rouge quand on approche de la limite
    if (nb > 900) {
        $('#compteur').addClass('erreur');
    } else {
        $('#compteur').removeClass('erreur');
    }
}


// ---------- Événements

$('#tri-anciens').click(function () { changerOrdre('anciens', this); });
$('#tri-recents').click(function () { changerOrdre('recents', this); });
$('#chat-input').on('input', mettreAJourCompteur);  // à chaque lettre tapée

$('#chat-form').submit(function (event) {
    event.preventDefault();  // empêche le rechargement de la page
    envoyerMessage();
});

// Entrée envoie le message, Maj + Entrée fait un retour à la ligne
$('#chat-input').keydown(function (event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        envoyerMessage();
    }
});

// Les boutons des messages sont créés après le chargement de la page :
// on écoute donc les clics sur la liste entière (« délégation d'événements »)
$('#chat-log').on('click', '.supprimer', function () {
    supprimerMessage($(this).data('id'));
});
$('#chat-log').on('click', '.signaler', function () {
    signalerMessage($(this).data('id'));
});

// Premier chargement, puis rafraîchissement toutes les 2 secondes
chargerMessages();
setInterval(chargerMessages, 2000);
