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
