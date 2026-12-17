/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createSearchNameVue(
    defaultName,
) {
    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                name: defaultName,
            };
        },
        mounted: function(event) {
        },
        methods: {
            clearConditions: function(event) {
                this.name = "";
            },
        },
    }).mount("#search-conditions-form");
}
