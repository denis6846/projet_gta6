// ===== Mode jour / nuit (toutes les pages)

// mode jour / nuit, garde en memoire avec localStorage
function apply_theme()
{
    if (localStorage.getItem("theme") == "nuit")
    {
        $("body").attr("class", "nuit");
        $("#theme").html("Mode jour");
    }
    else
    {
        $("body").attr("class", "");
        $("#theme").html("Mode nuit");
    }
}

$("#theme").click(function (){
    if (localStorage.getItem("theme") == "nuit")
        localStorage.setItem("theme", "jour");
    else
        localStorage.setItem("theme", "nuit");
    apply_theme();
});

apply_theme();


// ===== Recherche et tri des salons (page d'accueil)

var room_sort = "nom", room_order = "asc";

// on demande au serveur la liste des salons filtree et triee
function load_rooms()
{
    $.get(list_url, {search: $("#recherche").val(), sort: room_sort, order: room_order}, function (data){
        $("#salons").html(data);
    });
}

function select_button(button)
{
    $("#outils button").attr("class", "");
    $(button).attr("class", "choisi");
}

$("#recherche").keyup(load_rooms);

$("#nom-up").click(function (){room_sort = "nom"; room_order = "asc"; select_button(this); load_rooms()});
$("#nom-down").click(function (){room_sort = "nom"; room_order = "desc"; select_button(this); load_rooms()});
$("#msg-up").click(function (){room_sort = "messages"; room_order = "asc"; select_button(this); load_rooms()});
$("#msg-down").click(function (){room_sort = "messages"; room_order = "desc"; select_button(this); load_rooms()});


// ===== Chat (page d'un salon)

var message_order = "old";
var last_html = "";

// on recupere les messages du salon (en html) et on les affiche
function load_messages()
{
    $.get(messages_url, {order: message_order}, function (data){
        if (data != last_html)
        {
            last_html = data;
            $("#messages").html(data);
            if (message_order == "old")
                $("#messages").scrollTop($("#messages")[0].scrollHeight);
            else
                $("#messages").scrollTop(0);
        }
    });
}

function update_counter()
{
    var nb = $("#texte").val().length;
    $("#compteur").html(nb + " / 1000");
    if (nb > 900)
        $("#compteur").attr("class", "erreur");
    else
        $("#compteur").attr("class", "");
}

$("#anciens").click(function (){message_order = "old"; last_html = ""; $("#tri button").attr("class", ""); $(this).attr("class", "choisi"); load_messages()});
$("#recents").click(function (){message_order = "new"; last_html = ""; $("#tri button").attr("class", ""); $(this).attr("class", "choisi"); load_messages()});

$("#texte").keyup(update_counter);

// Entree envoie le message (Maj + Entree pour aller a la ligne)
$("#texte").keypress(function (event){
    if (event.key == "Enter" && !event.shiftKey)
    {
        if ($("#texte").val().trim() != "")
            $("#chat-form").submit();
        return false;
    }
});

// seulement sur la page d'un salon
if ($("#messages").length > 0)
{
    load_messages();
    setInterval(load_messages, 2000);
}
