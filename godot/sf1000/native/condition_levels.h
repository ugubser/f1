/* Complete isolated Windows ramps. Do not exceed the recorded plateaus
 * or change the device gain. Each definition requests 90 ms. */
static const unsigned springs[] = {
    333,350,366,383,400,416,433,450,466,483,500,516,533,550,566,
    583,600,616,633,650,667,683,700,716,733,750,766,783,800
};
static const unsigned dampers[] = {
    79,83,87,92,96,100,104,108,113,117,121,125,129,133,137,
    142,146,150,154,158,162,167,171,175,179,183,188,192,196,200
};
