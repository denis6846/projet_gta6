// Code commun à toutes les pages : le mode jour / nuit.
// Le mode nuit ajoute la classe « nuit » au body ; le CSS change alors les couleurs.

function appliquerTheme() {
    if (localStorage.getItem('theme') === 'nuit') {
        $('body').addClass('nuit');
        $('#theme-toggle').text('Mode jour');
    } else {
        $('body').removeClass('nuit');
        $('#theme-toggle').text('Mode nuit');
    }
}

function changerTheme() {
    if (localStorage.getItem('theme') === 'nuit') {
        localStorage.setItem('theme', 'jour');
    } else {
        localStorage.setItem('theme', 'nuit');
    }
    appliquerTheme();
}

$('#theme-toggle').click(changerTheme);
appliquerTheme();  // au chargement de la page, on remet le thème choisi la dernière fois
