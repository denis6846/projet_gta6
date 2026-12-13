var order = "old";
var last_html = "";

// on recupere les messages du salon (en html) et on les affiche
function load_messages()
{
    $.post(messages_url, {order: order, csrfmiddlewaretoken: csrf}, function (data){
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

function send_message()
{
    var text = $("#texte").val();
    if (text == "")
        return;
    $.post(send_url, {content: text, csrfmiddlewaretoken: csrf}, function (result){
        if (result == "ok")
        {
            $("#texte").val("");
            $("#statut").html("");
            update_counter();
            load_messages();
        }
        else
            $("#statut").html(result);
    });
}

function delete_message(id)
{
    if (!confirm("Supprimer ce message ?"))
        return;
    $.post(delete_url.replace("/0/", "/" + id + "/"), {csrfmiddlewaretoken: csrf}, function (result){
        if (result == "ok")
            load_messages();
        else
            $("#statut").html(result);
    });
}

function report_message(id)
{
    var reason = prompt("Pourquoi tu signales ce message ?");
    if (reason == null)
        return;
    $.post(report_url.replace("/0/", "/" + id + "/"), {reason: reason, csrfmiddlewaretoken: csrf}, function (result){
        if (result == "ok")
            $("#statut").html("Message signalé.");
        else
            $("#statut").html(result);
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
        send_message();
        return false;
    }
});

$("#chat-form").submit(function (){
    send_message();
    return false;
});

load_messages();
setInterval(load_messages, 2000);
