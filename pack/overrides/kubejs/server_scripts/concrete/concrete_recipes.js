ServerEvents.recipes(event => {

    // gravel + clay -> concrete pile
    event.shapeless(
        'arkaneworx:concrete_pile',
        [
            'minecraft:gravel',
            'minecraft:clay_ball'
        ]
    ).id('arkaneworx:concrete_mix')

    // Splashing: concrete pile -> light gray concrete (was IE Concrete; IE left the pack in Incursions I-17)
    event.custom({
        type: 'create:splashing',
        ingredients: [
            { item: 'arkaneworx:concrete_pile' }
        ],
        results: [
            { id: 'minecraft:light_gray_concrete', count: 1 }
        ]
    }).id('arkaneworx:concrete_splashing')
})
