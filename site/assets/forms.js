/* Contact and Prayer delivery. Loaded before assets/site.js.
   The HTML pages do not contain the inbox address; site.js reads this file.

   alias — the random string from FormSubmit's activation email
           (the line that says to use it in place of your email).
           Leave it as "" until that email arrives. Do not invent a value.
   email — used only while alias is empty, so the forms keep working.
           After a test submission arrives through the alias, set email to "".

   Steps are in site/README.md under "Forms".
*/
window.HGA_FORMS = {
  alias: "",
  email: "admin@rccghigherground.org"
};
