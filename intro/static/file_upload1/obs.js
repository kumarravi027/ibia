

//this script was previously used to generate the template, but is no longer in use

//need to get the text from the select element and need to pass that to the url on clicking the generate_csv button
const selectStudy=document.querySelector('#id_study')
const generateBtn=document.querySelector('#generate_csv_button')

generateBtn.addEventListener('click', function(){
    
    let selectedText=selectStudy.options[selectStudy.selectedIndex].text
    console.log(selectedText) //works fine
    if (selectedText!='---------' && window.location.hostname=='127.0.0.1'){
        window.location.href =window.location.origin+"/file_upload/generate-csv/"+selectedText;
        // window.location.href ="http://genomeindia.du.ac.in/ricelandraces/file_upload/generate-csv/"+selectedText;
    }else if (selectedText!='---------' && window.location.host!='127.0.0.1'){
        window.location.href =window.location.origin+"/ricelandraces/file_upload/generate-csv/"+selectedText;
    }
})