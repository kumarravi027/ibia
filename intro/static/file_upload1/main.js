//variables for storing the total number of forms in the respective Formset
let collaboratorsFormsIdx=$('#id_CollaboratorsForms-TOTAL_FORMS').val()-1;
let slideFormsIdx=$('#id_SlideForms-TOTAL_FORMS').val()-1;



//selecting the 'add' and 'remove' buttons for treatments
const collaboratorsBtn=document.querySelector('#add_Collaborators');
const removeCollaboratorsBtn=document.querySelector('#remove_Collaborators');

const slideBtn=document.querySelector('#add_slides');
const removeSlideBtn=document.querySelector('#remove_slides');


//each time the dynamic_forms or remove_forms is invoked the value of the hidden TOTAL_FORMS attribute needs to be updated
//in dynamic_forms and remove_forms var 'idx' tells us the current value of the TOTAL_FORMS
//dynamic forms adds 1 and remove forms subtracts 1 from the TOTAL_FORMS value
//the treatmentFormsIdx and TraitFormsIDx variables are only to ensure that the remove_forms does not remove the form if the total form value is 1

function dynamic_forms(formset, emptyset, appenddiv) {
    var idx=$('#id_'+formset+'-TOTAL_FORMS').val()
    //to copy the html within the emptyset and replace the __prefix__ with an index number
    var html_append=$(emptyset).html().replaceAll(/__prefix__/g, idx) // /g is a flag for global replace
    $('#id_'+formset+'-TOTAL_FORMS').val(parseInt(idx) + 1); //append the hidden total forms attribute
    $('<div/>',{html:html_append}).appendTo(appenddiv).slideDown('slow')
}

//function takes the formset name as arg
function remove_forms(formset){
    var idx=$('#id_'+formset+'-TOTAL_FORMS').val(); //recording the current value of the Formset TOTAL_FORMS hidden field
    var id_start="div_id_"+formset+"-"+(idx-1).toString(); 
    $("[id^="+id_start+"]").slideUp("normal", function(){
        $(this).remove();}); //selects and removes all ids starting with 'id_start'
        $('#id_'+formset+'-TOTAL_FORMS').val(parseInt(idx) - 1);
}

//for treatment form dynamic adding on click
$('#add_Collaborators').click(function () {
    dynamic_forms('CollaboratorsForms','#empty_form_Collaborators','#Collaborators_form_set');
    collaboratorsFormsIdx++;
    
})


//removing treatment form on click
$('#remove_Collaborators').click(function () {
    if (collaboratorsFormsIdx>0){ //checking if the number of forms is more than 0
        remove_forms('CollaboratorsForms');
        // $('#treatment_form_set hr:last').remove() not working for some reason
        collaboratorsFormsIdx--;
    }
})

//for making traits dynamic
$('#add_slides').click(function(){
    dynamic_forms('SlideForms','#empty_form_slide','#slide_form_set');
    slideFormsIdx++;
})

$('#remove_slides').click(function () {
    if (slideFormsIdx>0){
        remove_forms('SlideForms')
        slideFormsIdx--;
    }
})

document.addEventListener("DOMContentLoaded", function () {

    const addBtn =
        document.getElementById("add_Publication");

    const removeBtn =
        document.getElementById("remove_Publication");

    const formContainer =
        document.getElementById("Publication_form_set");

    const emptyForm =
        document.getElementById("empty_form_Publication");

    if (addBtn) {

        addBtn.addEventListener("click", function () {

            const totalForms =
                document.getElementById(
                    "id_PublicationForms-TOTAL_FORMS"
                );

            if (!totalForms) {
                console.error(
                    "PublicationForms-TOTAL_FORMS not found"
                );
                return;
            }

            let formNum =
                parseInt(totalForms.value);

            let newForm =
                emptyForm.innerHTML.replace(
                    /__prefix__/g,
                    formNum
                );

            formContainer.insertAdjacentHTML(
                "beforeend",
                newForm
            );

            totalForms.value = formNum + 1;
        });
    }

    if (removeBtn) {

        removeBtn.addEventListener("click", function () {

            let forms =
                formContainer.querySelectorAll(
                    ".publication-form"
                );

            if (forms.length > 1) {

                forms[forms.length - 1].remove();

                const totalForms =
                    document.getElementById(
                        "id_PublicationForms-TOTAL_FORMS"
                    );

                totalForms.value =
                    parseInt(totalForms.value) - 1;
            }
        });
    }
});

// //selecting the meta_trait input field
// const meta_trait_input=document.getElementById('id_meta_trait_text');


// $("#id_meta_trait_wrapper").mouseenter(function(){
//     //there is an additional div present below the input field called 'id_meta_trait_on_deck'
//     //this div is created by default by the django-ajax-selects package
//     //below we do a check to see if the length of the div within the 'id_meta_trait_on_deck' is greater than equal to 1
//     if ($("#id_meta_trait_on_deck>div").length>=1){
//         console.log("Disable Input Now");
//         $("#id_meta_trait_text").prop("disabled",true); //disables the input field for meta_trait
//     }else{
//         $("#id_meta_trait_text").prop("disabled",false);
//     }
// })
