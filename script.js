let currentStudent = "";
let chartInstance = null;

function searchStudent(){

let student = document.getElementById("studentInput").value.trim();

if(student===""){
alert("Enter Student ID");
return;
}

currentStudent = student;

fetch("/get/"+student)
.then(res=>res.json())
.then(data=>{

if(data.status==="not_found"){
alert("Student Not Found");
return;
}

document.getElementById("statusText").innerHTML =
"Student: "+data.student_name+
"<br>Total Attendance: "+data.attendance+"%";

drawChart(data.subjects);

// Medical status
if(data.request_status==="pending"){
document.getElementById("statusText").innerHTML += "<br>⏳ Medical Request Pending";
}
else if(data.request_status==="approved"){
document.getElementById("statusText").innerHTML += "<br>✅ Medical Request Approved";
}
else if(data.request_status==="rejected"){
document.getElementById("statusText").innerHTML += "<br>❌ Medical Request Rejected";
}

// Reason
if(data.reason){
document.getElementById("reasonShow").innerHTML="Reason: "+data.reason;
}else{
document.getElementById("reasonShow").innerHTML="";
}

// File
if(data.file){
document.getElementById("fileShow").innerHTML=
`<a href="/static/uploads/${data.file}" target="_blank">View Uploaded File</a>`;
}else{
document.getElementById("fileShow").innerHTML="";
}

});
}

function drawChart(subjectData){

const ctx = document.getElementById("attendanceChart").getContext("2d");

if(chartInstance){
chartInstance.destroy();
}

chartInstance = new Chart(ctx,{
type:'bar',
data:{
labels:Object.keys(subjectData),
datasets:[{
label:'Subject Attendance %',
data:Object.values(subjectData),
backgroundColor:['#3498db','#2ecc71','#f1c40f','#9b59b6','#e74c3c','#1abc9c','#e67e22','#34495e']
}]
},
options:{
scales:{
y:{beginAtZero:true,max:100}
}
}
});
}

function saveReason(){

let student = document.getElementById("studentInput").value.trim();
let reason = document.getElementById("reasonBox").value;
let file = document.getElementById("medicalFile").files[0];

if(student==="" || reason==="" || !file){
alert("Fill all fields");
return;
}

let formData = new FormData();
formData.append("student_id", student);
formData.append("reason", reason);
formData.append("file", file);

fetch("/submit",{method:"POST",body:formData})
.then(res=>res.text())
.then(data=>{
alert(data);
searchStudent();
});
}

function acceptMedical(){
fetch("/approve/"+currentStudent)
.then(res=>res.text())
.then(()=>{
alert("Approved");
searchStudent();
});
}

function rejectMedical(){
fetch("/reject/"+currentStudent)
.then(res=>res.text())
.then(()=>{
alert("Rejected");
searchStudent();
});
}