/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createEditPropertyVue(
    key, departmentId, departmentName, staffId, staffName
) {
    if (key) {
        axios.defaults.headers.common['X-Api-Key'] = key;
    }

    return Vue.createApp({
        delimiters: ["[[", "]]"],
        mixins: [dialogMixin],
        data() {
            return {
                key: key,
                department: departmentId,
                departmentName: departmentName,
                selectDepartments: [],
                selectedDepartment: departmentId,

                staff: staffId,
                staffName: staffName,
                selectStaffs: [],
                selectStaffHint: "",
                selectedStaff: staffId,
            };
        },
        mounted: function() {
            const form = document.querySelector('#data-form form');
            if (form) {
                form.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter') {
                        const tagName = e.target.tagName;
                        const type = e.target.type;
                        if (tagName !== 'TEXTAREA' && tagName !== 'A' && type !== 'submit' && type !== 'button') {
                            e.preventDefault();
                        }
                    }
                });
            }
        },
        methods: {
            // 担当部署モーダル制御
            openDepartmentModal: function(event) {
                this.reloadDepartments();
                this.selectedDepartment = this.department;
                this.showModal("selectDepartmentModal");
            },
            okCloseDepartmentModal: function(event) {
                this.department = this.selectedDepartment;
                let found = this.selectDepartments.find(d => d.id === this.selectedDepartment);
                this.departmentName = found ? found.department_name : "";
                this.hideModal("selectDepartmentModal");
            },
            cancelCloseDepartmentModal: function(event) {
                this.hideModal("selectDepartmentModal");
            },
            reloadDepartments: function() {
                let that = this;
                axios.get("/api/departments/")
                    .then(function(res) {
                        that.selectDepartments = res.data;
                    })
                    .catch(function() {
                        console.error("部署データの取得に失敗しました。");
                    });
            },

            // 担当者モーダル制御
            openStaffModal: function(event) {
                this.reloadStaffs();
                this.selectedStaff = this.staff;
                this.showModal("selectStaffModal");
            },
            okCloseStaffModal: function(event) {
                this.staff = this.selectedStaff;
                let found = this.selectStaffs.find(s => s.id === this.selectedStaff);
                this.staffName = found ? found.staff_name : "";
                this.selectStaffHint = "";
                this.hideModal("selectStaffModal");
            },
            cancelCloseStaffModal: function(event) {
                this.selectStaffHint = "";
                this.hideModal("selectStaffModal");
            },
            narrowDownStaffs: function(event) {
                this.reloadStaffs();
            },
            reloadStaffs: function() {
                let that = this;
                let url = "/api/staffs/";
                if (this.selectStaffHint) {
                    let hint = this.selectStaffHint.trim();
                    if (hint !== "") url += encodeURI(hint);
                }
                axios.get(url)
                    .then(function(res) {
                        that.selectStaffs = res.data;
                    })
                    .catch(function() {
                        console.error("スタッフデータの取得に失敗しました。");
                    });
            },
        }
    }).mount("#data-form");
}
