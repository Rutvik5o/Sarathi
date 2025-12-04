function googleTranslateElementInit() {
  new google.translate.TranslateElement({
    pageLanguage: 'en',
    // Add languages: English, Hindi, Gujarati, Bengali, Marathi, Tamil, Telugu, Arabic
    includedLanguages: 'en,hi,gu,bn,mr,ta,te,ar',
    layout: google.translate.TranslateElement.InlineLayout.SIMPLE,
    autoDisplay: false
  }, 'google_translate_element');
}