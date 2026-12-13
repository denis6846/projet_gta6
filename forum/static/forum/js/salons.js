var sort = "nom", order = "asc";

// on demande au serveur la liste des salons filtree et triee
function load_rooms()
{
    $.post(list_url, {search: $("#recherche").val(), sort: sort, order: order, csrfmiddlewaretoken: csrf}, function (data){
        $("#salons").html(data);
    });
}

function select_button(button)
{
    $("#outils button").attr("class", "");
    $(button).attr("class", "choisi");
}

$("#recherche").keyup(load_rooms);

$("#nom-up").click(function (){sort = "nom"; order = "asc"; select_button(this); load_rooms()});
$("#nom-down").click(function (){sort = "nom"; order = "desc"; select_button(this); load_rooms()});
$("#msg-up").click(function (){sort = "messages"; order = "asc"; select_button(this); load_rooms()});
$("#msg-down").click(function (){sort = "messages"; order = "desc"; select_button(this); load_rooms()});
