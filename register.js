const input = document.getElementById("student_images");

const preview = document.getElementById("preview");

if(input){

input.addEventListener("change",function(){

preview.innerHTML="";

Array.from(this.files).forEach(file=>{

const reader=new FileReader();

reader.onload=function(e){

preview.innerHTML+=`

<div class="col-md-3 mt-3">

<img src="${e.target.result}"

class="img-fluid rounded shadow">

<p class="text-center mt-2">${file.name}</p>

</div>

`;

};

reader.readAsDataURL(file);

});

});

}