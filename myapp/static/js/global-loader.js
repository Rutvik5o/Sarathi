$(document).ready(function () {
    // CHANGED: Added "static/" to the path
    $("#global-header").load("static/header.html", function (response, status, xhr) {

        if (status == "error") {
            console.log("Error loading header: " + xhr.status + " " + xhr.statusText);
        }

        // A. Highlight Active Menu Item
        var path = window.location.pathname;
        var page = path.split("/").pop();
        if(page === "") page = "index.html";

        $('#navigation a').each(function() {
            var href = $(this).attr('href');
            if (href === page) {
                $(this).parent().addClass('active');
            }
        });

        // B. Initialize Mobile Menu (Slicknav)
        if ($.fn.slicknav) {
             var menu = $('ul#navigation');
            if(menu.length){
                menu.slicknav({
                    prependTo: ".mobile_menu",
                    closedSymbol: '+',
                    openedSymbol:'-'
                });
            };
        }

        // C. Load Google Translate SCRIPT
        var script = document.createElement("script");
        script.type = "text/javascript";
        script.src = "//translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";
        document.body.appendChild(script);
    });

    // CHANGED: Added "static/" to the path
    $("#global-footer").load("static/footer.html", function(response, status, xhr) {
        if (status == "error") {
            console.log("Error loading footer: " + xhr.status + " " + xhr.statusText);
        }
    });
});

function googleTranslateElementInit() {
    new google.translate.TranslateElement({
        pageLanguage: 'en',
        includedLanguages: 'en,hi,gu,bn,mr,ta,te,ar',
        layout: google.translate.TranslateElement.InlineLayout.SIMPLE,
        autoDisplay: false
    }, 'google_translate_element');
}