/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
 */

function createSearchStaffVue(
    lastName,
) {
    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                last_name: lastName,
            };
        },
        mounted: function(event) {
        },
        methods: {
            clearConditions: function(event) {
                this.last_name = "";
            },
        },
    }).mount("#search-conditions-form");
}
