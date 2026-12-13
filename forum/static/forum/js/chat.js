var order = "old";
var last_html = "";

// on recupere les messages du salon (en html) et on les affiche
function load_messages()
{
    $.get(messages_url, {order: order}, function (data){
        if (data != last_html)
        {
            last_html = data;
            $("#messages").html(data);
            if (order == "old")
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

$("#anciens").click(function (){order = "old"; last_html = ""; $("#tri button").attr("class", ""); $(this).attr("class", "choisi"); load_messages()});
$("#recents").click(function (){order = "new"; last_html = ""; $("#tri button").attr("class", ""); $(this).attr("class", "choisi"); load_messages()});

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

load_messages();
setInterval(load_messages, 2000);
