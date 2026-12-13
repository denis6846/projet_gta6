// Page d'accueil : recherche et tri des salons, sans recharger la page.
// Même principe que le tableau du Titanic du TP3 : on lit les données, on les trie, on réaffiche.


// ---------- Recherche : on cache les salons dont le nom ne contient pas le texte tapé

function filtrerSalons() {
    var texte = $('#recherche').val().toLowerCase();
    var nbVisibles = 0;

    $('.salon').each(function () {
        var nom = $(this).data('nom');  // vient de l'attribut data-nom
        if (nom.includes(texte)) {
            $(this).removeClass('cache');
            nbVisibles = nbVisibles + 1;
        } else {
            $(this).addClass('cache');
        }
    });

    // On cache aussi les catégories qui n'ont plus aucun salon visible
    $('.categorie').each(function () {
        if ($(this).find('.salon:not(.cache)').length === 0) {
            $(this).addClass('cache');
        } else {
            $(this).removeClass('cache');
        }
    });

    // Message si rien ne correspond
    if (nbVisibles === 0) {
        $('#aucun-resultat').removeClass('cache');
    } else {
        $('#aucun-resultat').addClass('cache');
    }
}


// ---------- Tri : dans chaque catégorie, on trie les salons puis on les remet dans la liste

// cle : 'nom' ou 'messages' / croissant : true ou false
function trierSalons(cle, croissant) {
    $('.categorie ul').each(function () {
        var liste = $(this);
        var salons = liste.find('.salon').get();  // .get() donne un vrai tableau JavaScript

        salons.sort(function (a, b) {
            var x = $(a).data(cle);
            var y = $(b).data(cle);
            var resultat;
            if (cle === 'messages') {
                resultat = x - y;                                // nombres
            } else {
                resultat = String(x).localeCompare(String(y));  // texte (gère les accents)
            }
            if (croissant) {
                return resultat;
            }
            return -resultat;
        });

        // append() déplace chaque salon à la fin : ils se retrouvent dans le nouvel ordre
        for (const salon of salons) {
            liste.append(salon);
        }
    });
}

// Met en couleur le bouton de tri choisi
function choisirBouton(bouton) {
    $('#outils-salons button').removeClass('choisi');
    $(bouton).addClass('choisi');
}


// ---------- Événements

$('#recherche').on('input', filtrerSalons);  // à chaque lettre tapée

$('#tri-nom-az').click(function () { trierSalons('nom', true); choisirBouton(this); });
$('#tri-nom-za').click(function () { trierSalons('nom', false); choisirBouton(this); });
$('#tri-plus').click(function () { trierSalons('messages', false); choisirBouton(this); });
$('#tri-moins').click(function () { trierSalons('messages', true); choisirBouton(this); });
