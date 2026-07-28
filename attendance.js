const img=document.getElementById("classroom_image");

const preview=document.getElementById("attendancePreview");

if(img){

img.addEventListener("change",function(){

const reader=new FileReader();

reader.onload=function(e){

preview.src=e.target.result;

preview.style.display="block";

};

reader.readAsDataURL(this.files[0]);

});

}